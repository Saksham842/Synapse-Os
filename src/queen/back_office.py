"""Back Office Queen runner: executes 3 Playbook Packages with bounded reflection and human-assisted ceiling."""

from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in (
    ROOT,
    ROOT / "playbooks" / "back_office" / "receipt_scanner" / "toolbox",
    ROOT / "playbooks" / "back_office" / "expense_reconciler" / "toolbox",
    ROOT / "playbooks" / "back_office" / "bank_reconciliation" / "toolbox",
):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from src.db import init_db
from parse_normalize import run_parse_normalize
from verify_done_means import run_verify
from exact_match import run_exact_match
from cost_leak_check import run_cost_leak_check
from bank_match import run_bank_match

MAX_REFLECTION_RETRIES = 2


def run_back_office_queen(
    workspace_dir: Path = Path("workspace/finance-ops"),
    db_path: Path = Path("workspace/finance-ops/synapse.db"),
    max_retries: int = MAX_REFLECTION_RETRIES,
) -> dict:
    if max_retries > MAX_REFLECTION_RETRIES:
        raise ValueError(f"max_retries cannot exceed {MAX_REFLECTION_RETRIES}")

    conn = init_db(db_path)
    task_id = f"BO-{uuid.uuid4().hex[:8]}"
    conn.execute(
        "INSERT INTO tasks (id, playbook, status, autonomy_level) VALUES (?, ?, ?, ?)",
        (task_id, "back_office_queen", "running", "human-assisted"),
    )

    parsed_path = workspace_dir / "parsed" / "parsed_receipts.json"
    run_parse_normalize(workspace_dir / "inputs" / "receipts.json", parsed_path)
    run_verify(parsed_path, workspace_dir / "review" / "checklist.md")
    expense_res = run_exact_match(
        parsed_path,
        workspace_dir / "inputs" / "ledger_invoices.json",
        workspace_dir / "reconciled" / "expense_matches.json",
    )
    leaks_res = run_cost_leak_check(parsed_path, workspace_dir / "exceptions" / "cost_leaks.json")
    bank_res = run_bank_match(
        parsed_path,
        workspace_dir / "inputs" / "bank_feed.csv",
        workspace_dir / "reconciled" / "bank_matches.json",
    )

    # Bounded reflection loop (max 2 retries per itemized defect tag) before escalating to Approval Queue.
    escalated = 0
    for ex in leaks_res["exceptions"]:
        retries = 0
        while retries < max_retries:
            retries += 1
            # Deterministic re-check cannot clear hard-stop rules.md violations; escalate after max_retries.
        severities = [f["severity"] for f in ex["findings"]]
        top_severity = "CRITICAL" if "CRITICAL" in severities else "HIGH"
        conn.execute(
            """
            INSERT INTO approval_queue (task_id, record_id, severity, defect_tags, autonomy_level, decision)
            VALUES (?, ?, ?, ?, 'human-assisted', 'pending')
            """,
            (task_id, ex["record_id"], top_severity, ",".join(ex["defect_tags"])),
        )
        escalated += 1

    for pb in ("receipt_scanner", "expense_reconciler", "bank_reconciliation"):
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
        "task_id": task_id,
        "autonomy_level": "human-assisted",
        "max_retries": max_retries,
        "expense_matched": len(expense_res["matched"]),
        "bank_matched": len(bank_res["matched"]),
        "escalated_count": escalated,
        "llm_cost_usd": 0.0,
    }


if __name__ == "__main__":
    print(json.dumps(run_back_office_queen(), indent=2))
