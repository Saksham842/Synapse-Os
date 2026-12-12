"""Deterministic $0.00 bank feed matcher with ±3 day settlement tolerance."""

from __future__ import annotations

import csv
import json
import sys
from datetime import date
from pathlib import Path

RECEIPT_TOOLBOX = Path(__file__).resolve().parents[2] / "receipt_scanner" / "toolbox"
if str(RECEIPT_TOOLBOX) not in sys.path:
    sys.path.insert(0, str(RECEIPT_TOOLBOX))

from parse_normalize import normalize_vendor


def _match_row(rec: dict, bank_rows: list[dict], used_bank_ids: set[str]) -> dict | None:
    rec_date = date.fromisoformat(rec["date_iso"])
    rec_amt = round(float(rec["total"]), 2)
    for row in bank_rows:
        if row["bank_tx_id"] in used_bank_ids:
            continue
        bank_vendor, _, _ = normalize_vendor(row["merchant"])
        bank_amt = round(float(row["amount"]), 2)
        bank_date = date.fromisoformat(row["posted_date"])
        if bank_vendor == rec["vendor_normalized"] and abs(bank_amt - rec_amt) < 0.01 and abs((bank_date - rec_date).days) <= 3:
            return row
    return None


def run_bank_match(parsed_path: Path, bank_csv_path: Path, output_path: Path) -> dict:
    parsed_records = json.loads(parsed_path.read_text(encoding="utf-8"))["records"]
    with bank_csv_path.open(encoding="utf-8") as fh:
        bank_rows = list(csv.DictReader(fh))

    used_bank_ids: set[str] = set()
    matched: list[dict] = []
    unmatched: list[dict] = []

    for rec in parsed_records:
        hit = _match_row(rec, bank_rows, used_bank_ids)
        if hit:
            used_bank_ids.add(hit["bank_tx_id"])
            matched.append(
                {
                    "record_id": rec["record_id"],
                    "bank_tx_id": hit["bank_tx_id"],
                    "amount": rec["total"],
                    "date_delta_days": abs((date.fromisoformat(hit["posted_date"]) - date.fromisoformat(rec["date_iso"])).days),
                }
            )
        else:
            unmatched.append(rec)

    payload = {"matched": matched, "unmatched": unmatched, "llm_cost_usd": 0.0}
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


if __name__ == "__main__":
    run_bank_match(
        Path("workspace/finance-ops/parsed/parsed_receipts.json"),
        Path("workspace/finance-ops/inputs/bank_feed.csv"),
        Path("workspace/finance-ops/reconciled/bank_matches.json"),
    )
