"""Deterministic $0.00 cost leak detector enforcing rules.md human-interrupt triggers."""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECEIPT_TOOLBOX = Path(__file__).resolve().parents[2] / "receipt_scanner" / "toolbox"
if str(RECEIPT_TOOLBOX) not in sys.path:
    sys.path.insert(0, str(RECEIPT_TOOLBOX))

from verify_done_means import CONFIDENCE_FLOOR, verify_receipts


def run_cost_leak_check(
    parsed_path: Path,
    output_path: Path,
    confidence_floor: float = CONFIDENCE_FLOOR,
) -> dict:
    records = json.loads(parsed_path.read_text(encoding="utf-8"))["records"]
    verified = verify_receipts(records, confidence_floor=confidence_floor)
    rec_by_id = {r["record_id"]: r for r in records}

    exceptions = []
    for row in verified:
        if not row["passed"]:
            exceptions.append(
                {
                    "record_id": row["record_id"],
                    "vendor_normalized": rec_by_id[row["record_id"]]["vendor_normalized"],
                    "total": rec_by_id[row["record_id"]]["total"],
                    "defect_tags": row["defect_tags"],
                    "findings": row["findings"],
                }
            )

    payload = {"exceptions": exceptions, "llm_cost_usd": 0.0}
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


if __name__ == "__main__":
    run_cost_leak_check(
        Path("workspace/finance-ops/parsed/parsed_receipts.json"),
        Path("workspace/finance-ops/exceptions/cost_leaks.json"),
    )
