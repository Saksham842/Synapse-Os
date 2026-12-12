"""Stage 0 tests: SYNTHETIC_BENCHMARK_100 generator and $0.00 receipt_scanner toolbox."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "playbooks" / "back_office" / "receipt_scanner" / "toolbox"))

from generate_synthetic_smb import BENCHMARK_LABEL, generate_dataset
from parse_normalize import (
    normalize_currency,
    normalize_date,
    normalize_invoice_id,
    normalize_vendor,
    run_parse_normalize,
)
from verify_done_means import run_verify, verify_receipts


def test_generator_deterministic_reproducibility(tmp_path: Path) -> None:
    dir_a = tmp_path / "run_a"
    dir_b = tmp_path / "run_b"
    generate_dataset(dir_a, seed=42)
    generate_dataset(dir_b, seed=42)

    for rel in (
        "inputs/receipts.json",
        "inputs/bank_feed.csv",
        "inputs/ledger_invoices.json",
        "ground_truth.json",
    ):
        assert (dir_a / rel).read_text(encoding="utf-8") == (dir_b / rel).read_text(encoding="utf-8")


def test_generated_100_records_schema_and_edge_cases(tmp_path: Path) -> None:
    gt = generate_dataset(tmp_path, seed=42)
    assert gt["benchmark"] == BENCHMARK_LABEL
    assert gt["count"] == 100
    assert len(gt["records"]) == 100

    receipts = json.loads((tmp_path / "inputs" / "receipts.json").read_text(encoding="utf-8"))
    ledger = json.loads((tmp_path / "inputs" / "ledger_invoices.json").read_text(encoding="utf-8"))
    with (tmp_path / "inputs" / "bank_feed.csv").open(encoding="utf-8") as fh:
        bank_rows = list(csv.DictReader(fh))

    assert len(receipts["records"]) == 100
    assert len(ledger["records"]) == 100
    assert len(bank_rows) == 100

    categories = {r["category"] for r in gt["records"]}
    assert categories == {
        "exact_match",
        "date_shifted_match",
        "duplicate_charge",
        "vendor_spend_spike",
        "missing_po",
        "tax_rounding_delta",
        "unverified_vendor",
    }

    for rec in receipts["records"]:
        assert rec["benchmark"] == BENCHMARK_LABEL
        assert isinstance(rec["total"], float)
        assert rec["record_id"].startswith("REC-")


def test_toolbox_parse_normalize_and_verify_edge_cases(tmp_path: Path) -> None:
    assert normalize_date("Nov 05, 2026") == "2026-11-05"
    assert normalize_date("11/05/2026") == "2026-11-05"
    assert normalize_currency("USD 1,240.50") == 1240.50
    assert normalize_invoice_id("inv-1042") == "INV-1042"

    canon, verified, _ = normalize_vendor("APEX LUMBER & SUPPLY INC")
    assert canon == "Apex Lumber & Supply" and verified is True

    _, unverified, _ = normalize_vendor("Unknown Hardware Co")
    assert unverified is False

    generate_dataset(tmp_path, seed=42)
    parsed = run_parse_normalize(tmp_path / "inputs" / "receipts.json", tmp_path / "parsed" / "parsed_receipts.json")
    assert len(parsed) == 100
    assert all(r["llm_cost_usd"] == 0.0 for r in parsed)

    verified_rows = run_verify(tmp_path / "parsed" / "parsed_receipts.json", tmp_path / "review" / "checklist.md")
    all_tags = {tag for row in verified_rows for tag in row["defect_tags"]}
    assert {"unverified_vendor", "duplicate_invoice", "vendor_spend_spike", "missing_po_ref", "tax_rounding_delta"} <= all_tags
    assert (tmp_path / "review" / "checklist.md").exists()


def test_confidence_threshold_drops_low_confidence() -> None:
    sample = [
        {
            "record_id": "REC-999",
            "vendor_normalized": "Shell Fleet",
            "vendor_verified": True,
            "vendor_baseline": 950.0,
            "invoice_id_normalized": "INV-9999",
            "date_iso": "2026-11-10",
            "subtotal": 100.0,
            "tax": 8.0,
            "total": 108.10,
            "po_ref": None,
        }
    ]
    res_default = verify_receipts(sample, confidence_floor=0.80)
    assert "tax_rounding_delta" in res_default[0]["defect_tags"]

    res_strict = verify_receipts(sample, confidence_floor=0.995)
    assert res_strict[0]["defect_tags"] == []
