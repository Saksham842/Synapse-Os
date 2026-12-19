"""Back Office Queen runner: executes 3 Playbook Packages with bounded reflection and human-assisted ceiling."""

from __future__ import annotations

import json
from pathlib import Path

from src.db import init_db
from src.paths import DEFAULT_DB, DEFAULT_WORKSPACE, ensure_toolbox_paths
from src.queen._common import MAX_REFLECTION_RETRIES, finalize_queen_task, start_queen_task

ensure_toolbox_paths()

from parse_normalize import run_parse_normalize
from verify_done_means import run_verify
from exact_match import run_exact_match
from cost_leak_check import run_cost_leak_check
from bank_match import run_bank_match


def run_back_office_queen(
    workspace_dir: Path = DEFAULT_WORKSPACE,
    db_path: Path = DEFAULT_DB,
    max_retries: int = MAX_REFLECTION_RETRIES,
) -> dict:
    conn = init_db(db_path)
    task_id = start_queen_task(conn, "BO", "back_office_queen", max_retries)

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

    escalated_rows = [
        {
            "record_id": ex["record_id"],
            "severity": "CRITICAL" if "CRITICAL" in [f["severity"] for f in ex["findings"]] else "HIGH",
            "defect_tags": ex["defect_tags"],
        }
        for ex in leaks_res["exceptions"]
    ]
    finalize_queen_task(
        conn,
        "back_office",
        task_id,
        escalated_rows,
        ("receipt_scanner", "expense_reconciler", "bank_reconciliation"),
    )
    conn.close()

    return {
        "task_id": task_id,
        "autonomy_level": "human-assisted",
        "max_retries": max_retries,
        "expense_matched": len(expense_res["matched"]),
        "bank_matched": len(bank_res["matched"]),
        "escalated_count": len(escalated_rows),
        "llm_cost_usd": 0.0,
    }


if __name__ == "__main__":
    print(json.dumps(run_back_office_queen(), indent=2))
