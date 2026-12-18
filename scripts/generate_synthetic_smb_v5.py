"""v5 Hold-out Synthetic SMB Benchmark with 5 NEW noise types not in v2/v3/v4 (seed=505)."""

from __future__ import annotations

import json
import random
from pathlib import Path

BENCHMARK_V5_LABEL = "SYNTHETIC_BENCHMARK_V5_HOLDOUT_50"


def generate_v5_holdout(output_dir: Path = Path("workspace/finance-ops-v5"), seed: int = 505) -> dict:
    rng = random.Random(seed)
    novel_types = [
        ("html_entity_vendor", "Apex Lumber &amp; Supply", "INV-7001", "2026-11-12", "$160.00", 160.0, None, "Online order"),
        ("percentage_discount_memo", "Shell Fleet", "INV-7002", "2026-11-13", "$180.00", 180.0, None, "Applied 10% early-pay discount"),
        ("future_postdated_invoice", "Metro Electrical Wholesale", "INV-7003", "2027-06-15", "$210.00", 210.0, None, "Postdated billing"),
        ("split_currency_symbol", "Valley Plumbing Supply", "INV-7004", "2026-11-15", "US$ 145.00", 145.0, None, "Counter receipt"),
        ("duplicate_suffix_alpha", "Home Depot Pro", "INV-7005-REV2", "2026-11-16", "$295.00", 295.0, None, "Revised invoice missing PO"),
    ]

    records: list[dict] = []
    gt: list[dict] = []
    for idx in range(1, 51):
        rec_id = f"V5-{idx:03d}"
        if idx <= 25:
            ntype, v_raw, inv_raw, d_raw, tot_raw, tot, po, memo = novel_types[(idx - 1) % len(novel_types)]
            is_novel_noisy = True
            is_exc = ntype in ("future_postdated_invoice", "duplicate_suffix_alpha")
        else:
            ntype = "clean_control"
            v_raw = rng.choice(["Shell Fleet", "Apex Lumber & Supply", "Jobber"])
            inv_raw = f"INV-{7100 + idx}"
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
            "benchmark": BENCHMARK_V5_LABEL,
            "vendor_raw": v_raw,
            "invoice_id_raw": inv_raw if idx <= 25 and ntype == "duplicate_suffix_alpha" else f"{inv_raw}-{idx}",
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
            "benchmark": BENCHMARK_V5_LABEL,
            "noise_type": ntype,
            "is_novel_noisy": is_novel_noisy,
            "is_exception": is_exc,
        })

    (output_dir / "inputs").mkdir(parents=True, exist_ok=True)
    (output_dir / "inputs" / "receipts.json").write_text(
        json.dumps({"benchmark": BENCHMARK_V5_LABEL, "seed": seed, "records": records}, indent=2), encoding="utf-8"
    )
    gt_payload = {"benchmark": BENCHMARK_V5_LABEL, "seed": seed, "count": len(gt), "records": gt}
    (output_dir / "ground_truth.json").write_text(json.dumps(gt_payload, indent=2), encoding="utf-8")
    return gt_payload


if __name__ == "__main__":
    out = generate_v5_holdout()
    print(json.dumps({"benchmark": out["benchmark"], "count": out["count"], "novel_noisy_count": sum(1 for r in out["records"] if r["is_novel_noisy"])}))
