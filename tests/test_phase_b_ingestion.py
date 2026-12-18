"""Phase-B TDD suite: real-world PDF/CSV ingestion, fail-closed gate, anonymizer, pilot runner, API."""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "playbooks" / "back_office" / "receipt_scanner" / "toolbox"))

FIXTURES = ROOT / "tests" / "fixtures"


def test_clean_pdf_parses_at_zero_cost() -> None:
    from ingest_files import ingest_pdf

    res = ingest_pdf(FIXTURES / "clean_receipt.pdf")
    assert res["needs_llm_or_human"] is False
    assert res["llm_cost_usd"] == 0.0
    assert res["vendor_normalized"] == "Shell Fleet"
    assert res["invoice_id_normalized"] == "INV-3001"
    assert res["date_iso"] == "2026-11-12"
    assert res["total"] == 142.50


def test_scanned_and_multicurrency_pdfs_fail_closed() -> None:
    from ingest_files import ingest_pdf

    scanned = ingest_pdf(FIXTURES / "scanned_empty.pdf")
    assert scanned["needs_llm_or_human"] is True
    assert "empty_or_scanned_pdf" in scanned["escalation_reason"]

    multi = ingest_pdf(FIXTURES / "multi_currency.pdf")
    assert multi["needs_llm_or_human"] is True
    assert "multiple_or_non_ledger_currency" in multi["escalation_reason"]


def test_messy_bank_csv_auto_detects_aliases() -> None:
    from ingest_files import ingest_bank_csv

    rows = ingest_bank_csv(FIXTURES / "messy_bank.csv")
    assert len(rows) == 2
    assert rows[0]["posted_date"] == "2026-11-12"
    assert rows[0]["amount"] == 142.50
    assert rows[1]["amount"] == -50.00


def test_pilot_runner_anonymizes_pii_and_enforces_ceiling(tmp_path: Path) -> None:
    from scripts.run_pilot_dataset import anonymize_text, run_pilot_dataset

    cleaned = anonymize_text("Contact billing@shellfleet.example or 555-123-4567 Acct 9876543210")
    assert "billing@shellfleet.example" not in cleaned
    assert "555-123-4567" not in cleaned
    assert "9876543210" not in cleaned

    summary = run_pilot_dataset(
        receipts_dir=FIXTURES,
        bank_csv=FIXTURES / "messy_bank.csv",
        anonymize=True,
        output_root=tmp_path / "pilot_runs",
        db_path=tmp_path / "pilot.db",
    )
    assert summary["autonomy_level"] == "human-assisted"
    assert summary["auto_decided"] >= 1
    assert summary["escalated"] >= 2
    assert Path(summary["run_dir"]).exists()


def test_api_finance_ingest_validates_and_queues(tmp_path: Path) -> None:
    from src.api.server import app

    client = TestClient(app)
    bad = client.post("/api/finance/ingest", files={"files": ("bad.txt", b"hello", "text/plain")})
    assert bad.status_code == 400

    with (FIXTURES / "clean_receipt.pdf").open("rb") as f1, (FIXTURES / "scanned_empty.pdf").open("rb") as f2:
        ok = client.post(
            "/api/finance/ingest",
            files=[
                ("files", ("clean_receipt.pdf", f1, "application/pdf")),
                ("files", ("scanned_empty.pdf", f2, "application/pdf")),
            ],
        )
    assert ok.status_code == 200
    body = ok.json()
    assert body["auto_decided"] >= 1
    assert body["escalated"] >= 1
