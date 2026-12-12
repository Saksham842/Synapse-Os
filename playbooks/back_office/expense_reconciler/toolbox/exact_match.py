"""Deterministic $0.00 exact matcher between parsed receipts and ledger invoices."""

from __future__ import annotations

import json
from pathlib import Path


def run_exact_match(parsed_path: Path, ledger_path: Path, output_path: Path) -> dict:
    parsed_records = json.loads(parsed_path.read_text(encoding="utf-8"))["records"]
    ledger_records = json.loads(ledger_path.read_text(encoding="utf-8"))["records"]

    ledger_index: dict[tuple[str, str, float], dict] = {}
    for row in ledger_records:
        key = (row["vendor"], row["invoice_id"], round(float(row["amount"]), 2))
        ledger_index.setdefault(key, row)

    matched: list[dict] = []
    unmatched: list[dict] = []
    for rec in parsed_records:
        key = (rec["vendor_normalized"], rec["invoice_id_normalized"], round(float(rec["total"]), 2))
        hit = ledger_index.get(key)
        if hit:
            matched.append({"record_id": rec["record_id"], "ledger_id": hit["ledger_id"], "amount": rec["total"]})
        else:
            unmatched.append(rec)

    result = {"matched": matched, "unmatched": unmatched, "llm_cost_usd": 0.0}
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    run_exact_match(
        Path("workspace/finance-ops/parsed/parsed_receipts.json"),
        Path("workspace/finance-ops/inputs/ledger_invoices.json"),
        Path("workspace/finance-ops/reconciled/expense_matches.json"),
    )
