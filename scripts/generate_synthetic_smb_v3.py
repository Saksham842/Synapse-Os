"""v3 Hold-out Synthetic SMB Benchmark with novel noise types NOT in toolbox/ rules (seed=303)."""

from __future__ import annotations

import json
import random
from pathlib import Path

BENCHMARK_V3_LABEL = "SYNTHETIC_BENCHMARK_V3_HOLDOUT_50"


def generate_v3_holdout(output_dir: Path = Path("workspace/finance-ops-v3"), seed: int = 303) -> dict:
    rng = random.Random(seed)
    noise_types = [
        ("unicode_homoglyph_vendor", "Shëll Fléet", "INV-9001", "2026-11-05", "$140.00", 140.00, None, "Standard fuel"),
        ("foreign_currency_tag", "Apex Lumber & Supply", "INV-9002", "2026-11-06", "CAD $280.00", 280.00, "PO-2026-9002", "Cross-border pickup"),
        ("ordinal_date_noise", "Metro Electrical Wholesale", "INV-9003", "Nov 5th '26", "$195.00", 195.00, None, "Counter order"),
        ("multiline_invoice_id", "Valley Plumbing Supply", "INV\n9004", "2026-11-07", "$310.00", 310.00, None, "Missing PO above $250"),
        ("ambiguous_credit_memo", "Home Depot Pro", "INV-9005", "2026-11-08", "-$85.00", -85.00, None, "Store credit / refund?"),
    ]

    records: list[dict] = []
    gt: list[dict] = []
    for idx in range(1, 51):
        rec_id = f"V3-{idx:03d}"
        if idx <= 25:
            ntype, v_raw, inv_raw, d_raw, tot_raw, tot, po, memo = noise_types[(idx - 1) % len(noise_types)]
            is_novel_noisy = True
            is_exc = ntype in ("multiline_invoice_id", "ambiguous_credit_memo")
        else:
            ntype = "clean_control"
            v_raw = rng.choice(["Shell Fleet", "Apex Lumber & Supply", "Jobber"])
            inv_raw = f"INV-{9100 + idx}"
            d_raw = "2026-11-10"
            tot = round(rng.uniform(40.0, 220.0), 2)
            tot_raw = f"${tot:.2f}"
            po = None
            memo = "Routine charge"
            is_novel_noisy = False
            is_exc = False

        sub = round(tot / 1.08, 2)
        tax = round(tot - sub, 2)
        records.append({
            "record_id": rec_id,
            "benchmark": BENCHMARK_V3_LABEL,
            "vendor_raw": v_raw,
            "invoice_id_raw": f"{inv_raw}-{idx}",
            "date_raw": d_raw,
            "subtotal": sub,
            "tax": tax,
            "total_raw": tot_raw,
            "total": tot,
            "po_ref": po,
            "memo": memo,
        })
        gt.append({
            "record_id": rec_id,
            "benchmark": BENCHMARK_V3_LABEL,
            "noise_type": ntype,
            "is_novel_noisy": is_novel_noisy,
            "is_exception": is_exc,
        })

    (output_dir / "inputs").mkdir(parents=True, exist_ok=True)
    (output_dir / "inputs" / "receipts.json").write_text(
        json.dumps({"benchmark": BENCHMARK_V3_LABEL, "seed": seed, "records": records}, indent=2), encoding="utf-8"
    )
    gt_payload = {"benchmark": BENCHMARK_V3_LABEL, "seed": seed, "count": len(gt), "records": gt}
    (output_dir / "ground_truth.json").write_text(json.dumps(gt_payload, indent=2), encoding="utf-8")
    return gt_payload


if __name__ == "__main__":
    out = generate_v3_holdout()
    print(json.dumps({"benchmark": out["benchmark"], "count": out["count"], "novel_noisy_count": sum(1 for r in out["records"] if r["is_novel_noisy"])}))
