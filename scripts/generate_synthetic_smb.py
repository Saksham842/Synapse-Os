"""Deterministic 100-record Synthetic SMB Benchmark generator (SYNTHETIC_BENCHMARK_100)."""

from __future__ import annotations

import argparse
import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path

BENCHMARK_LABEL = "SYNTHETIC_BENCHMARK_100"
COMPANY_NAME = "Hartley Services & Contracting"

VENDORS = [
    ("Apex Lumber & Supply", ["Apex Lumber & Supply", "APEX LUMBER & SUPPLY INC", "apex lumber"], 2400.0),
    ("Metro Electrical Wholesale", ["Metro Electrical Wholesale", "METRO ELECTRICAL", "Metro Elec Whls"], 1800.0),
    ("Valley Plumbing Supply", ["Valley Plumbing Supply", "VALLEY PLUMBING", "Valley Plumbing Co"], 1200.0),
    ("Shell Fleet", ["Shell Fleet", "SHELL FLEET #412", "Shell Fleet Card"], 950.0),
    ("Chevron Commercial", ["Chevron Commercial", "CHEVRON COMM #09", "Chevron Fleet"], 650.0),
    ("Sunbelt Rentals", ["Sunbelt Rentals", "SUNBELT RENTALS LLC", "Sunbelt Equip"], 1500.0),
    ("Home Depot Pro", ["Home Depot Pro", "HOME DEPOT PRO - WEST", "The Home Depot Pro"], 800.0),
    ("Jobber", ["Jobber", "JOBBER SAAS", "GetJobber"], 249.0),
    ("QuickBooks Online", ["QuickBooks Online", "INTUIT QUICKBOOKS", "QuickBooks"], 99.0),
]

CATEGORY_SPECS = (
    [("exact_match", "LOW")] * 55
    + [("date_shifted_match", "LOW")] * 15
    + [("duplicate_charge", "CRITICAL")] * 8
    + [("vendor_spend_spike", "HIGH")] * 8
    + [("missing_po", "HIGH")] * 6
    + [("tax_rounding_delta", "HIGH")] * 5
    + [("unverified_vendor", "CRITICAL")] * 3
)


def _format_messy_date(d: date, rng: random.Random) -> str:
    fmt = rng.choice(["%Y-%m-%d", "%m/%d/%Y", "%b %d, %Y"])
    return d.strftime(fmt)


def _format_messy_currency(amount: float, rng: random.Random) -> str:
    style = rng.choice(["dollar", "usd", "comma"])
    if style == "dollar":
        return f"${amount:,.2f}"
    if style == "usd":
        return f"USD {amount:.2f}"
    return f"{amount:,.2f}"


def generate_dataset(output_dir: Path, seed: int = 42) -> dict:
    rng = random.Random(seed)
    base_date = date(2026, 11, 1)

    categories = list(CATEGORY_SPECS)
    rng.shuffle(categories)

    receipts: list[dict] = []
    bank_rows: list[dict] = []
    ledger_invoices: list[dict] = []
    ground_truth: list[dict] = []

    for idx, (category, severity) in enumerate(categories, start=1):
        rec_id = f"REC-{idx:03d}"
        inv_num = 1000 + idx
        tx_date = base_date + timedelta(days=rng.randint(0, 27))

        if category == "unverified_vendor":
            vendor_canon = rng.choice(["Unknown Hardware Co", "FastCash Fuel Stop", "Unlisted Contractor LLC"])
            vendor_raw = vendor_canon.upper()
            baseline = 300.0
        else:
            vendor_canon, aliases, baseline = rng.choice(VENDORS)
            vendor_raw = rng.choice(aliases)

        if category == "vendor_spend_spike":
            subtotal = round(baseline * rng.uniform(1.30, 1.75), 2)
        else:
            subtotal = round(rng.uniform(45.0, min(baseline * 0.65, 650.0)), 2)

        tax = round(subtotal * 0.08, 2)
        total = round(subtotal + tax, 2)
        if category == "tax_rounding_delta":
            total = round(total + rng.choice([0.05, 0.07, 0.11, -0.06]), 2)

        po_ref: str | None = f"PO-2026-{2000 + idx}" if total >= 250.0 else None
        if category == "missing_po":
            if total < 250.0:
                subtotal = round(rng.uniform(260.0, 480.0), 2)
                tax = round(subtotal * 0.08, 2)
                total = round(subtotal + tax, 2)
            po_ref = None

        raw_inv_id = f"inv-{inv_num}" if idx % 2 == 0 else f"INV {inv_num}"
        if category == "duplicate_charge" and idx > 1:
            prev = receipts[-1]
            raw_inv_id = prev["invoice_id_raw"]
            vendor_raw = prev["vendor_raw"]
            vendor_canon = ground_truth[-1]["vendor_canonical"]
            subtotal = prev["subtotal"]
            tax = prev["tax"]
            total = prev["total"]
            po_ref = prev["po_ref"]

        receipt = {
            "record_id": rec_id,
            "benchmark": BENCHMARK_LABEL,
            "vendor_raw": vendor_raw,
            "invoice_id_raw": raw_inv_id,
            "date_raw": _format_messy_date(tx_date, rng),
            "subtotal": subtotal,
            "tax": tax,
            "total_raw": _format_messy_currency(total, rng),
            "total": total,
            "po_ref": po_ref,
            "payment_method": "fuel_card" if "Fuel" in vendor_canon or "Shell" in vendor_canon or "Chevron" in vendor_canon else "corporate_card",
        }
        receipts.append(receipt)

        shift_days = rng.choice([-3, -2, -1, 1, 2, 3]) if category == "date_shifted_match" else 0
        bank_date = tx_date + timedelta(days=shift_days)
        bank_rows.append(
            {
                "bank_tx_id": f"BNK-{idx:03d}",
                "posted_date": bank_date.isoformat(),
                "merchant": vendor_raw,
                "amount": f"{total:.2f}",
                "reference": f"INV-{inv_num}",
                "benchmark": BENCHMARK_LABEL,
            }
        )

        ledger_invoices.append(
            {
                "ledger_id": f"LDG-{idx:03d}",
                "vendor": vendor_canon,
                "invoice_id": f"INV-{inv_num}",
                "invoice_date": tx_date.isoformat(),
                "amount": total,
                "po_ref": po_ref,
                "benchmark": BENCHMARK_LABEL,
            }
        )

        ground_truth.append(
            {
                "record_id": rec_id,
                "benchmark": BENCHMARK_LABEL,
                "category": category,
                "expected_severity": severity,
                "is_exception": category not in ("exact_match", "date_shifted_match"),
                "vendor_canonical": vendor_canon,
                "invoice_id_canonical": f"INV-{inv_num}" if category != "duplicate_charge" else ground_truth[-1]["invoice_id_canonical"],
                "date_iso": tx_date.isoformat(),
                "total": total,
            }
        )

    inputs_dir = output_dir / "inputs"
    inputs_dir.mkdir(parents=True, exist_ok=True)

    (inputs_dir / "receipts.json").write_text(
        json.dumps({"benchmark": BENCHMARK_LABEL, "company": COMPANY_NAME, "seed": seed, "records": receipts}, indent=2),
        encoding="utf-8",
    )
    (inputs_dir / "ledger_invoices.json").write_text(
        json.dumps({"benchmark": BENCHMARK_LABEL, "company": COMPANY_NAME, "seed": seed, "records": ledger_invoices}, indent=2),
        encoding="utf-8",
    )
    with (inputs_dir / "bank_feed.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["bank_tx_id", "posted_date", "merchant", "amount", "reference", "benchmark"])
        writer.writeheader()
        writer.writerows(bank_rows)

    gt_payload = {"benchmark": BENCHMARK_LABEL, "company": COMPANY_NAME, "seed": seed, "count": len(ground_truth), "records": ground_truth}
    (output_dir / "ground_truth.json").write_text(json.dumps(gt_payload, indent=2), encoding="utf-8")
    return gt_payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate SYNTHETIC_BENCHMARK_100 Finance-Ops dataset.")
    parser.add_argument("--output-dir", type=Path, default=Path("workspace/finance-ops"))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    gt = generate_dataset(args.output_dir, seed=args.seed)
    print(f"Generated {gt['count']} {BENCHMARK_LABEL} records in {args.output_dir}")


if __name__ == "__main__":
    main()
