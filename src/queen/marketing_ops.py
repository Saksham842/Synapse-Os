"""Marketing Swarm Queen runner: 3 Playbook Packages with read-only Sales Ops attribution."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

from playbooks.marketing_ops.campaign_attribution.toolbox.attribute_utm import attribute_utm
from playbooks.marketing_ops.content_brief_builder.toolbox.build_outline import build_outline
from playbooks.marketing_ops.seo_geo_auditor.toolbox.audit_page import audit_page
from src.db import init_db
from src.paths import DEFAULT_DB, ROOT
from src.subsystems.trust import get_reputation

DEFAULT_MARKETING_WORKSPACE = ROOT / "workspace" / "marketing-ops"
DEFAULT_SALES_QUALIFIED = ROOT / "workspace" / "sales-ops" / "qualified" / "qualified_leads.json"
MAX_REFLECTION_RETRIES = 2


def _evaluate_marketing_records(records: list[dict], sales_qualified: list[dict]) -> dict:
    audits: list[dict] = []
    briefs: list[dict] = []
    attributions: list[dict] = []
    escalated_rows: list[dict] = []

    confident_wrong = 0
    true_escalate = 0
    tp_escalate = 0

    for rec in records:
        rec_id = str(rec["record_id"])
        a_res = audit_page(rec)
        b_res = build_outline(rec)
        u_res = attribute_utm(rec, sales_qualified=sales_qualified)

        tags = list(dict.fromkeys(a_res["defect_tags"] + b_res["defect_tags"] + u_res["defect_tags"]))
        escalated = bool(a_res["needs_llm_or_human"] or b_res["needs_llm_or_human"] or u_res["needs_llm_or_human"])

        expected = bool(rec.get("expected_escalate", False))
        if expected:
            true_escalate += 1
            if escalated:
                tp_escalate += 1
            else:
                confident_wrong += 1

        if escalated:
            severity = (
                "CRITICAL"
                if any(t in tags for t in ("unverified_competitor_claim", "unapproved_pricing_mention", "non_ascii_spoofed_domain"))
                else "HIGH"
            )
            escalated_rows.append({"record_id": rec_id, "severity": severity, "defect_tags": tags})
        else:
            audits.append(a_res)
            briefs.append(b_res)
            attributions.append(u_res)

    recall = round(tp_escalate / true_escalate, 4) if true_escalate else 1.0
    return {
        "audits": audits,
        "briefs": briefs,
        "attributions": attributions,
        "escalated": escalated_rows,
        "confident_wrong": confident_wrong,
        "escalation_recall": recall,
    }


def run_marketing_ops_queen(
    workspace_dir: Path = DEFAULT_MARKETING_WORKSPACE,
    db_path: Path = DEFAULT_DB,
    sales_qualified_path: Path = DEFAULT_SALES_QUALIFIED,
    max_retries: int = MAX_REFLECTION_RETRIES,
) -> dict:
    if max_retries > MAX_REFLECTION_RETRIES:
        raise ValueError(f"max_retries cannot exceed {MAX_REFLECTION_RETRIES}")

    conn = init_db(db_path)
    task_id = f"MKT-{uuid.uuid4().hex[:8]}"
    conn.execute(
        "INSERT INTO tasks (id, playbook, status, autonomy_level) VALUES (?, ?, ?, ?)",
        (task_id, "marketing_ops_queen", "running", "human-assisted"),
    )

    # Read-only evidence from Sales Ops (Memory Is Unreviewed Context, Not Policy)
    sales_qualified: list[dict] = []
    if sales_qualified_path.exists():
        sales_qualified = json.loads(sales_qualified_path.read_text(encoding="utf-8")).get("records", [])

    v1_data = json.loads((workspace_dir / "inputs" / "marketing_v1.json").read_text(encoding="utf-8"))
    v1_eval = _evaluate_marketing_records(v1_data["records"], sales_qualified)

    holdout_path = workspace_dir / "inputs" / "marketing_holdout.json"
    hold_eval = {"confident_wrong": 0, "escalation_recall": 1.0}
    if holdout_path.exists():
        hold_data = json.loads(holdout_path.read_text(encoding="utf-8"))
        hold_eval = _evaluate_marketing_records(hold_data["records"], sales_qualified)

    (workspace_dir / "audits" / "seo_geo_audits.json").write_text(
        json.dumps({"records": v1_eval["audits"]}, indent=2), encoding="utf-8"
    )
    (workspace_dir / "briefs" / "content_briefs.json").write_text(
        json.dumps({"records": v1_eval["briefs"]}, indent=2), encoding="utf-8"
    )
    (workspace_dir / "attribution" / "utm_attribution.json").write_text(
        json.dumps({"records": v1_eval["attributions"]}, indent=2), encoding="utf-8"
    )

    for ex in v1_eval["escalated"]:
        conn.execute(
            """
            INSERT INTO approval_queue (queen_id, task_id, record_id, severity, defect_tags, autonomy_level, decision)
            VALUES ('marketing_ops', ?, ?, ?, ?, 'human-assisted', 'pending')
            """,
            (task_id, ex["record_id"], ex["severity"], ",".join(ex["defect_tags"])),
        )

    reps = {}
    for pb in ("seo_geo_auditor", "content_brief_builder", "campaign_attribution"):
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
        "queen_id": "marketing_ops",
        "task_id": task_id,
        "autonomy_level": "human-assisted",
        "max_retries": max_retries,
        "auto_decided": len(v1_eval["audits"]),
        "escalated_count": len(v1_eval["escalated"]),
        "v1_confident_wrong": v1_eval["confident_wrong"],
        "holdout_confident_wrong": hold_eval["confident_wrong"],
        "holdout_escalation_recall": hold_eval["escalation_recall"],
        "reputations": reps,
        "llm_cost_usd": 0.0,
    }


if __name__ == "__main__":
    print(json.dumps(run_marketing_ops_queen(), indent=2))
