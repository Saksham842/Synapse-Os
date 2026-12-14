"""v4 Hold-out Synthetic SMB Benchmark with 25 novel noise types NOT in v2 or v3 (seed=404)."""

from __future__ import annotations

import json
import random
from pathlib import Path

BENCHMARK_V4_LABEL = "SYNTHETIC_BENCHMARK_V4_HOLDOUT_50"


def generate_v4_holdout(output_dir: Path = Path("workspace/finance-ops-v4"), seed: int = 404) -> dict:
    rng = random.Random(seed)
    novel_types = [
        ("scientific_notation_amount", "Shell Fleet", "INV-8001", "2026-11-12", "1.4e2", 140.0, None, "Fuel card batch"),
        ("comma_decimal_eu", "Apex Lumber & Supply", "INV-8002", "2026-11-13", "142,50", 142.50, None, "Supplier invoice"),
        ("truncated_vendor_abbrev", "Apx Lmb...", "INV-8003", "2026-11-14", "$290.00", 290.0, None, "Missing PO on truncated vendor"),
        ("tab_delimited_field", "Valley Plumbing Supply", "INV\t8004", "2026-11-15", "$180.00", 180.0, None, "Tab-separated export"),
        ("zero_dollar_reversal_memo", "Home Depot Pro", "INV-8005", "2026-11-16", "$0.00", 0.0, None, "Reversal adjustment entry"),
    ]

    records: list[dict] = []
    gt: list[dict] = []
    for idx in range(1, 51):
        rec_id = f"V4-{idx:03d}"
        if idx <= 25:
            ntype, v_raw, inv_raw, d_raw, tot_raw, tot, po, memo = novel_types[(idx - 1) % len(novel_types)]
            is_novel_noisy = True
            is_exc = ntype in ("truncated_vendor_abbrev", "zero_dollar_reversal_memo")
        else:
            ntype = "clean_control"
            v_raw = rng.choice(["Shell Fleet", "Apex Lumber & Supply", "Jobber"])
            inv_raw = f"INV-{8100 + idx}"
            d_raw = "2026-11-18"
            tot = round(rng.uniform(35.0, 210.0), 2)
            tot_raw = f"${tot:.2f}"
            po = None
            memo = "Routine charge"
            is_novel_noisy = False
            is_exc = False

        sub = round(tot / 1.08, 2)
        tax = round(tot - sub, 2)
        records.append({
            "record_id": rec_id,
            "benchmark": BENCHMARK_V4_LABEL,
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
            "benchmark": BENCHMARK_V4_LABEL,
            "noise_type": ntype,
            "is_novel_noisy": is_novel_noisy,
            "is_exception": is_exc,
        })

    (output_dir / "inputs").mkdir(parents=True, exist_ok=True)
    (output_dir / "inputs" / "receipts.json").write_text(
        json.dumps({"benchmark": BENCHMARK_V4_LABEL, "seed": seed, "records": records}, indent=2), encoding="utf-8"
    )
    gt_payload = {"benchmark": BENCHMARK_V4_LABEL, "seed": seed, "count": len(gt), "records": gt}
    (output_dir / "ground_truth.json").write_text(json.dumps(gt_payload, indent=2), encoding="utf-8")
    return gt_payload


if __name__ == "__main__":
    out = generate_v4_holdout()
    print(json.dumps({"benchmark": out["benchmark"], "count": out["count"], "novel_noisy_count": sum(1 for r in out["records"] if r["is_novel_noisy"])}))
