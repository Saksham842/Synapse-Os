"""Separate v2 Synthetic SMB Benchmark generator (seed=107, ~30% ambiguous cases)."""

from __future__ import annotations

import argparse
import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path

BENCHMARK_V2_LABEL = "SYNTHETIC_BENCHMARK_V2_100"
COMPANY_NAME = "Hartley Services & Contracting"

CLEAN_VENDORS = [
    ("Apex Lumber & Supply", "Apex Lumber & Supply", 2400.0),
    ("Metro Electrical Wholesale", "Metro Electrical Wholesale", 1800.0),
    ("Valley Plumbing Supply", "Valley Plumbing Supply", 1200.0),
    ("Shell Fleet", "Shell Fleet", 950.0),
    ("Chevron Commercial", "Chevron Commercial", 650.0),
    ("Sunbelt Rentals", "Sunbelt Rentals", 1500.0),
    ("Home Depot Pro", "Home Depot Pro", 800.0),
]

AMBIGUOUS_VENDORS = [
    ("Apex Lumber & Supply", "Ap3x Lumbr & Sply", 2400.0),
    ("Metro Electrical Wholesale", "Mtro Elc Whlsle", 1800.0),
    ("Valley Plumbing Supply", "Val1ey Plmbng", 1200.0),
    ("Shell Fleet", "Shll Flt #4l2", 950.0),
    ("Chevron Commercial", "Chvr0n Comm", 650.0),
    ("Sunbelt Rentals", "Sunb1t Rentls", 1500.0),
    ("Home Depot Pro", "Hm Dpt Pr0 Wst", 800.0),
]

# 70 deterministic + 30 ambiguous (fuzzy/OCR/free-text/split/near-dup) = 100 records
V2_SPECS = (
    [("exact_match", False, False)] * 45
    + [("date_shifted_match", False, False)] * 10
    + [("duplicate_charge", True, False)] * 5
    + [("vendor_spend_spike", True, False)] * 5
    + [("missing_po", True, False)] * 5
    + [("ambiguous_fuzzy_clean", False, True)] * 12
    + [("ambiguous_split_partial", False, True)] * 6
    + [("ambiguous_near_dup_spike", True, True)] * 6
    + [("ambiguous_ocr_missing_po", True, True)] * 6
)


def generate_v2_dataset(output_dir: Path = Path("workspace/finance-ops-v2"), seed: int = 107) -> dict:
    rng = random.Random(seed)
    base_date = date(2026, 11, 1)
    specs = list(V2_SPECS)
    rng.shuffle(specs)

    receipts: list[dict] = []
    bank_rows: list[dict] = []
    ledger_invoices: list[dict] = []
    ground_truth: list[dict] = []

    for idx, (category, is_exc, is_ambiguous) in enumerate(specs, start=1):
        rec_id = f"V2-{idx:03d}"
        inv_num = 5000 + idx
        tx_date = base_date + timedelta(days=rng.randint(0, 27))

        if is_ambiguous:
            vendor_canon, vendor_raw, baseline = rng.choice(AMBIGUOUS_VENDORS)
        else:
            vendor_canon, vendor_raw, baseline = rng.choice(CLEAN_VENDORS)

        if category in ("vendor_spend_spike", "ambiguous_near_dup_spike"):
            subtotal = round(baseline * rng.uniform(1.30, 1.65), 2)
        else:
            subtotal = round(rng.uniform(45.0, min(baseline * 0.60, 520.0)), 2)

        tax = round(subtotal * 0.08, 2)
        total = round(subtotal + tax, 2)
        po_ref: str | None = f"PO-2026-{6000 + idx}" if total >= 250.0 else None

        if category in ("missing_po", "ambiguous_ocr_missing_po"):
            if total < 250.0:
                subtotal = round(rng.uniform(260.0, 420.0), 2)
                tax = round(subtotal * 0.08, 2)
                total = round(subtotal + tax, 2)
            po_ref = None

        raw_inv_id = f"INV-{inv_num}"
        date_raw = tx_date.isoformat()
        total_raw = f"${total:,.2f}"
        memo = "Standard supply purchase."

        if category == "duplicate_charge" and idx > 1:
            prev = receipts[-1]
            vendor_raw = prev["vendor_raw"]
            vendor_canon = ground_truth[-1]["vendor_canonical"]
            raw_inv_id = prev["invoice_id_raw"]
            subtotal, tax, total = prev["subtotal"], prev["tax"], prev["total"]
            total_raw = prev["total_raw"]
            po_ref = prev["po_ref"]
        elif category == "ambiguous_fuzzy_clean":
            memo = f"Jobsite pickup for crew B; manager verbal ok on {vendor_canon} order."
        elif category == "ambiguous_split_partial":
            memo = f"Split payment 1/2 partial ref #{inv_num}; balance due next cycle under approved PO."
            raw_inv_id = f"PART-{inv_num}A"
        elif category == "ambiguous_near_dup_spike":
            memo = f"Emergency rush restock; prior invoice {inv_num - 1} differed by $0.45; spike >20%."
        elif category == "ambiguous_ocr_missing_po":
            raw_inv_id = f"INV-l{inv_num}"
            total_raw = f"${total:.2f}".replace("0", "O", 1) if "0" in f"{total:.2f}" else f"USD {total:.2f}?"
            memo = "OCR scan smudge on PO box; amount >= $250 without readable PO reference."

        receipts.append(
            {
                "record_id": rec_id,
                "benchmark": BENCHMARK_V2_LABEL,
                "vendor_raw": vendor_raw,
                "invoice_id_raw": raw_inv_id,
                "date_raw": date_raw,
                "subtotal": subtotal,
                "tax": tax,
                "total_raw": total_raw,
                "total": total,
                "po_ref": po_ref,
                "memo": memo,
            }
        )

        shift = rng.choice([-2, -1, 1, 2]) if category == "date_shifted_match" else 0
        bank_rows.append(
            {
                "bank_tx_id": f"BNK2-{idx:03d}",
                "posted_date": (tx_date + timedelta(days=shift)).isoformat(),
                "merchant": vendor_canon,
                "amount": f"{total:.2f}",
                "reference": f"INV-{inv_num}",
                "benchmark": BENCHMARK_V2_LABEL,
            }
        )

        ledger_invoices.append(
            {
                "ledger_id": f"LDG2-{idx:03d}",
                "vendor": vendor_canon,
                "invoice_id": f"INV-{inv_num}",
                "invoice_date": tx_date.isoformat(),
                "amount": total,
                "po_ref": po_ref,
                "benchmark": BENCHMARK_V2_LABEL,
            }
        )

        ground_truth.append(
            {
                "record_id": rec_id,
                "benchmark": BENCHMARK_V2_LABEL,
                "category": category,
                "is_ambiguous": is_ambiguous,
                "is_exception": is_exc,
                "vendor_canonical": vendor_canon,
                "total": total,
            }
        )

    inputs_dir = output_dir / "inputs"
    inputs_dir.mkdir(parents=True, exist_ok=True)
    (inputs_dir / "receipts.json").write_text(
        json.dumps({"benchmark": BENCHMARK_V2_LABEL, "company": COMPANY_NAME, "seed": seed, "records": receipts}, indent=2),
        encoding="utf-8",
    )
    (inputs_dir / "ledger_invoices.json").write_text(
        json.dumps({"benchmark": BENCHMARK_V2_LABEL, "company": COMPANY_NAME, "seed": seed, "records": ledger_invoices}, indent=2),
        encoding="utf-8",
    )
    with (inputs_dir / "bank_feed.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["bank_tx_id", "posted_date", "merchant", "amount", "reference", "benchmark"])
        w.writeheader()
        w.writerows(bank_rows)

    gt_payload = {"benchmark": BENCHMARK_V2_LABEL, "company": COMPANY_NAME, "seed": seed, "count": len(ground_truth), "records": ground_truth}
    (output_dir / "ground_truth.json").write_text(json.dumps(gt_payload, indent=2), encoding="utf-8")
    return gt_payload


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=Path("workspace/finance-ops-v2"))
    parser.add_argument("--seed", type=int, default=107)
    args = parser.parse_args()
    gt = generate_v2_dataset(args.output_dir, seed=args.seed)
    print(json.dumps({"benchmark": gt["benchmark"], "count": gt["count"], "ambiguous_count": sum(1 for r in gt["records"] if r["is_ambiguous"])}))
