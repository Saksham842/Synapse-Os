"""Deterministic $0.00 DONE MEANS verifier emitting itemized defect tags (confidence >= 0.80)."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

CONFIDENCE_FLOOR = 0.80


def verify_receipts(records: list[dict], confidence_floor: float = CONFIDENCE_FLOOR) -> list[dict]:
    seen_invoices: dict[tuple[str, str], str] = {}
    seen_amounts: list[tuple[str, float, date, str]] = []
    results: list[dict] = []

    for rec in records:
        findings: list[dict] = []

        if not rec.get("vendor_verified", False):
            findings.append({"tag": "unverified_vendor", "severity": "CRITICAL", "confidence": 0.98})

        inv_key = (rec["vendor_normalized"], rec["invoice_id_normalized"])
        rec_date = date.fromisoformat(rec["date_iso"])
        is_dup = inv_key in seen_invoices or any(
            v == rec["vendor_normalized"] and abs(amt - rec["total"]) < 0.01 and abs((rec_date - d).days) <= 3
            for v, amt, d, _ in seen_amounts
        )
        if is_dup:
            findings.append({"tag": "duplicate_invoice", "severity": "CRITICAL", "confidence": 0.97})
        else:
            seen_invoices[inv_key] = rec["record_id"]
            seen_amounts.append((rec["vendor_normalized"], rec["total"], rec_date, rec["record_id"]))

        baseline = rec.get("vendor_baseline")
        if baseline and rec["total"] > baseline * 1.20:
            findings.append({"tag": "vendor_spend_spike", "severity": "HIGH", "confidence": 0.95})

        if rec["total"] >= 250.0 and not rec.get("po_ref"):
            findings.append({"tag": "missing_po_ref", "severity": "HIGH", "confidence": 0.96})

        if abs((rec["subtotal"] + rec["tax"]) - rec["total"]) > 0.02:
            findings.append({"tag": "tax_rounding_delta", "severity": "HIGH", "confidence": 0.99})

        kept = [f for f in findings if f["confidence"] >= confidence_floor and f["severity"] in ("CRITICAL", "HIGH")]
        results.append(
            {
                "record_id": rec["record_id"],
                "passed": len(kept) == 0,
                "defect_tags": [f["tag"] for f in kept],
                "findings": kept,
                "llm_cost_usd": 0.0,
            }
        )

    return results


def run_verify(parsed_path: Path, checklist_path: Path) -> list[dict]:
    payload = json.loads(parsed_path.read_text(encoding="utf-8"))
    verified = verify_receipts(payload["records"])
    flagged = [v for v in verified if not v["passed"]]
    checklist_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# DONE MEANS Checklist (`receipt_scanner`)",
        "",
        f"- Total records checked: {len(verified)}",
        f"- Passed: {len(verified) - len(flagged)}",
        f"- Flagged (CRITICAL/HIGH, confidence >= 0.80): {len(flagged)}",
        "- LLM Cost: $0.00",
    ]
    checklist_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return verified


if __name__ == "__main__":
    run_verify(
        Path("workspace/finance-ops/parsed/parsed_receipts.json"),
        Path("workspace/finance-ops/review/checklist.md"),
    )
