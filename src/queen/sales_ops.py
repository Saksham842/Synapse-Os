"""Sales Ops Queen runner: executes 3 Playbook Packages with bounded reflection and human-assisted ceiling."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

from playbooks.sales_ops.crm_hygiene.toolbox.detect_crm_issues import detect_crm_issues
from playbooks.sales_ops.lead_qualifier.toolbox.score_lead import score_lead
from playbooks.sales_ops.proposal_drafter.toolbox.assemble_quote import assemble_quote
from src.db import init_db
from src.paths import DEFAULT_DB, ROOT
from src.subsystems.trust import get_reputation

DEFAULT_SALES_WORKSPACE = ROOT / "workspace" / "sales-ops"
MAX_REFLECTION_RETRIES = 2


def _evaluate_records(records: list[dict]) -> dict:
    qualified: list[dict] = []
    proposals: list[dict] = []
    escalated_rows: list[dict] = []

    crm_res = detect_crm_issues(records)
    crm_by_id = {f["record_id"]: f for f in crm_res["flags"]}

    confident_wrong = 0
    true_escalate = 0
    tp_escalate = 0

    for rec in records:
        rec_id = str(rec["record_id"])
        lead_res = score_lead(rec)
        quote_res = assemble_quote(rec)
        crm_flag = crm_by_id.get(rec_id)

        tags = list(dict.fromkeys(
            lead_res["defect_tags"]
            + quote_res["defect_tags"]
            + (crm_flag["defect_tags"] if crm_flag else [])
        ))
        escalated = bool(lead_res["needs_llm_or_human"] or quote_res["needs_llm_or_human"] or crm_flag)

        expected = bool(rec.get("expected_escalate", False))
        if expected:
            true_escalate += 1
            if escalated:
                tp_escalate += 1
            else:
                confident_wrong += 1

        if escalated:
            severity = "CRITICAL" if (crm_flag and crm_flag["severity"] == "CRITICAL") or "custom_legal_terms" in tags or "discount_gt_10pct" in tags else "HIGH"
            escalated_rows.append({"record_id": rec_id, "severity": severity, "defect_tags": tags})
        else:
            qualified.append(lead_res)
            proposals.append(quote_res)

    recall = round(tp_escalate / true_escalate, 4) if true_escalate else 1.0
    return {
        "qualified": qualified,
        "proposals": proposals,
        "crm_flags": crm_res["flags"],
        "escalated": escalated_rows,
        "confident_wrong": confident_wrong,
        "escalation_recall": recall,
    }


def run_sales_ops_queen(
    workspace_dir: Path = DEFAULT_SALES_WORKSPACE,
    db_path: Path = DEFAULT_DB,
    max_retries: int = MAX_REFLECTION_RETRIES,
) -> dict:
    if max_retries > MAX_REFLECTION_RETRIES:
        raise ValueError(f"max_retries cannot exceed {MAX_REFLECTION_RETRIES}")

    conn = init_db(db_path)
    task_id = f"SO-{uuid.uuid4().hex[:8]}"
    conn.execute(
        "INSERT INTO tasks (id, playbook, status, autonomy_level) VALUES (?, ?, ?, ?)",
        (task_id, "sales_ops_queen", "running", "human-assisted"),
    )

    v1_data = json.loads((workspace_dir / "inputs" / "sales_v1.json").read_text(encoding="utf-8"))
    v1_eval = _evaluate_records(v1_data["records"])

    holdout_path = workspace_dir / "inputs" / "sales_holdout.json"
    hold_eval = {"confident_wrong": 0, "escalation_recall": 1.0}
    if holdout_path.exists():
        hold_data = json.loads(holdout_path.read_text(encoding="utf-8"))
        hold_eval = _evaluate_records(hold_data["records"])

    (workspace_dir / "qualified" / "qualified_leads.json").write_text(
        json.dumps({"records": v1_eval["qualified"]}, indent=2), encoding="utf-8"
    )
    (workspace_dir / "proposals" / "draft_proposals.json").write_text(
        json.dumps({"records": v1_eval["proposals"]}, indent=2), encoding="utf-8"
    )
    (workspace_dir / "crm_flags" / "crm_issues.json").write_text(
        json.dumps({"flags": v1_eval["crm_flags"]}, indent=2), encoding="utf-8"
    )

    for ex in v1_eval["escalated"]:
        conn.execute(
            """
            INSERT INTO approval_queue (queen_id, task_id, record_id, severity, defect_tags, autonomy_level, decision)
            VALUES ('sales_ops', ?, ?, ?, ?, 'human-assisted', 'pending')
            """,
            (task_id, ex["record_id"], ex["severity"], ",".join(ex["defect_tags"])),
        )

    reps = {}
    for pb in ("lead_qualifier", "proposal_drafter", "crm_hygiene"):
        reps[pb] = get_reputation(conn, pb)
        conn.execute(
            """
            INSERT INTO agent_runs (task_id, playbook, model_used, autonomy_level, tokens_in, tokens_out, cost_usd, latency_ms)
            VALUES (?, ?, 'toolbox_deterministic', 'human-assisted', 0, 0, 0.0, 0.0)
            """,
            (task_id, pb),
        )

    conn.execute("UPDATE tasks SET status = 'awaiting_approval' WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

    return {
        "queen_id": "sales_ops",
        "task_id": task_id,
        "autonomy_level": "human-assisted",
        "max_retries": max_retries,
        "auto_decided": len(v1_eval["qualified"]),
        "escalated_count": len(v1_eval["escalated"]),
        "v1_confident_wrong": v1_eval["confident_wrong"],
        "holdout_confident_wrong": hold_eval["confident_wrong"],
        "holdout_escalation_recall": hold_eval["escalation_recall"],
        "reputations": reps,
        "llm_cost_usd": 0.0,
    }


if __name__ == "__main__":
    print(json.dumps(run_sales_ops_queen(), indent=2))
