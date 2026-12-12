"""Stage 1 TDD suite: expense_reconciler, bank_reconciliation, doctor, Back Office Queen, Approval Queue, baseline."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "playbooks" / "back_office" / "receipt_scanner" / "toolbox"))
sys.path.insert(0, str(ROOT / "playbooks" / "back_office" / "expense_reconciler" / "toolbox"))
sys.path.insert(0, str(ROOT / "playbooks" / "back_office" / "bank_reconciliation" / "toolbox"))

from generate_synthetic_smb import generate_dataset
from parse_normalize import run_parse_normalize


def test_expense_reconciler_exact_match_and_cost_leaks(tmp_path: Path) -> None:
    from exact_match import run_exact_match
    from cost_leak_check import run_cost_leak_check

    generate_dataset(tmp_path, seed=42)
    run_parse_normalize(tmp_path / "inputs" / "receipts.json", tmp_path / "parsed" / "parsed_receipts.json")

    matched = run_exact_match(
        tmp_path / "parsed" / "parsed_receipts.json",
        tmp_path / "inputs" / "ledger_invoices.json",
        tmp_path / "reconciled" / "expense_matches.json",
    )
    assert len(matched["matched"]) > 0
    assert matched["llm_cost_usd"] == 0.0

    leaks = run_cost_leak_check(
        tmp_path / "parsed" / "parsed_receipts.json",
        tmp_path / "exceptions" / "cost_leaks.json",
    )
    tags = {item["tag"] for ex in leaks["exceptions"] for item in ex["findings"]}
    assert {"duplicate_invoice", "vendor_spend_spike", "missing_po_ref", "unverified_vendor"} <= tags
    assert all(f["confidence"] >= 0.80 for ex in leaks["exceptions"] for f in ex["findings"])


def test_bank_reconciliation_and_recheck_open_items(tmp_path: Path) -> None:
    from bank_match import run_bank_match
    from recheck_open_items import recheck_exceptions

    generate_dataset(tmp_path, seed=42)
    run_parse_normalize(tmp_path / "inputs" / "receipts.json", tmp_path / "parsed" / "parsed_receipts.json")

    res = run_bank_match(
        tmp_path / "parsed" / "parsed_receipts.json",
        tmp_path / "inputs" / "bank_feed.csv",
        tmp_path / "reconciled" / "bank_matches.json",
    )
    assert len(res["matched"]) >= 70
    assert res["llm_cost_usd"] == 0.0

    open_items = [
        {"record_id": "REC-OPEN-1", "vendor_normalized": "Shell Fleet", "date_iso": "2026-11-10", "total": 125.00, "resolved": False}
    ]
    new_bank_rows = [
        {"bank_tx_id": "BNK-NEW-1", "posted_date": "2026-11-12", "merchant": "SHELL FLEET #412", "amount": "125.00"}
    ]
    rechecked = recheck_exceptions(open_items, new_bank_rows)
    assert rechecked["resolved_count"] == 1
    assert rechecked["items"][0]["resolved"] is True
    assert rechecked["llm_cost_usd"] == 0.0


def test_doctor_checks_all_three_playbooks() -> None:
    from doctor import check_playbooks

    report = check_playbooks(ROOT / "playbooks" / "back_office")
    assert report["ok"] is True
    assert set(report["playbooks"].keys()) == {"receipt_scanner", "expense_reconciler", "bank_reconciliation"}


def test_back_office_queen_bounded_reflection_and_queue(tmp_path: Path) -> None:
    from src.db import init_db
    from src.queen.back_office import run_back_office_queen
    from src.queue.cli_queue import approve_item, list_pending, reject_item

    generate_dataset(tmp_path, seed=42)
    db_path = tmp_path / "stage1.db"
    conn = init_db(db_path)

    summary = run_back_office_queen(workspace_dir=tmp_path, db_path=db_path, max_retries=2)
    assert summary["autonomy_level"] == "human-assisted"
    assert summary["max_retries"] == 2
    assert summary["escalated_count"] > 0

    pending = list_pending(conn)
    assert len(pending) == summary["escalated_count"]
    first_id = pending[0]["id"]

    approve_item(conn, first_id)
    if len(pending) > 1:
        diff_path = reject_item(
            conn,
            pending[1]["id"],
            reason="Vendor alias missing in PLAYBOOK",
            playbook_path=ROOT / "playbooks" / "back_office" / "expense_reconciler" / "PLAYBOOK.md",
            diffs_dir=tmp_path / "review" / "playbook_diffs",
        )
        assert diff_path.exists()
        assert "---" in diff_path.read_text(encoding="utf-8")
    conn.close()


def test_baseline_metrics_evaluator(tmp_path: Path) -> None:
    from benchmarks.run_baseline import evaluate_predictions

    generate_dataset(tmp_path, seed=42)
    gt = json.loads((tmp_path / "ground_truth.json").read_text(encoding="utf-8"))
    preds = {r["record_id"]: r["is_exception"] for r in gt["records"]}
    metrics = evaluate_predictions(preds, gt["records"])
    assert metrics["total"] == 100
    assert metrics["accuracy"] == 1.0
