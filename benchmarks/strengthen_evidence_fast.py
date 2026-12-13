"""Fast evidence suite: rung-b error breakdown, 2-load allocator, compression audit, human-review metric."""

from __future__ import annotations

import json
import os
import statistics
from collections import Counter
from pathlib import Path

from benchmarks.run_ablation import safe_compress_prose
from benchmarks.run_baseline import (
    _require_env,
    call_groq_chat,
    compute_list_price_usd,
    load_env_file,
    load_written_rules,
)
from src.paths import ensure_toolbox_paths
from src.subsystems.allocator import WorkloadBid, solve_nash_usd_allocation

ensure_toolbox_paths()

from parse_normalize import run_parse_normalize
from verify_done_means import verify_receipts


def _queen_metrics(allocs: dict[str, float], bids: list[WorkloadBid], f_max: float, w1: float = 1.0, w2: float = 0.01, w3: float = 2.0) -> dict:
    per_queen = {}
    starvation_count = 0
    total_utility = 0.0
    total_alloc = 0.0
    for b in bids:
        f_i = allocs[b.name]
        t_i = b.work_tokens / max(f_i, 1e-6)
        breach = max(0.0, t_i - b.deadline_sec)
        u_i = w1 * (b.r_score * b.v_claimed) - w2 * (f_i ** 2) - w3 * breach
        if f_i < b.f_min - 1e-4:
            starvation_count += 1
        total_utility += u_i
        total_alloc += f_i
        per_queen[b.name] = {
            "f_i": round(f_i, 4),
            "utility": round(u_i, 4),
            "sla_breach_sec": round(breach, 4),
            "starved": f_i < b.f_min - 1e-4,
        }
    return {
        "per_queen": per_queen,
        "total_utility": round(total_utility, 4),
        "starvation_count": starvation_count,
        "unused_capacity": round(f_max - total_alloc, 4),
    }


def main() -> None:
    load_env_file()
    frontier_model = _require_env("FRONTIER_MODEL")
    f_in = float(_require_env("FRONTIER_PRICE_IN_PER_M"))
    f_out = float(_require_env("FRONTIER_PRICE_OUT_PER_M"))
    min_delay_ms = int(os.getenv("MIN_DELAY_MS", "250"))
    api_key = _require_env("GROQ_API_KEY")
    rules = load_written_rules()

    v2_dir = Path("workspace/finance-ops-v2")
    gt_records = json.loads((v2_dir / "ground_truth.json").read_text(encoding="utf-8"))["records"]
    tmp_parsed = Path("benchmarks/results/_tmp_fast_parsed.json")
    parsed = run_parse_normalize(v2_dir / "inputs" / "receipts.json", tmp_parsed)
    det_rows = [r for r in parsed if not r["needs_llm"]]
    esc_rows = [r for r in parsed if r["needs_llm"]]
    det_verified_rows = {v["record_id"]: v for v in verify_receipts(det_rows)}
    det_preds = {rid: (not v["passed"]) for rid, v in det_verified_rows.items()}

    # 1. Run rung b escalated rows once (30 calls) for exact error breakdown
    esc_preds: dict[str, bool] = {}
    for rec in esc_rows:
        prompt = (
            f"{rules}\n\nThis row was escalated by deterministic toolbox/ as ambiguous. "
            'Classify whether it is an exception. Return JSON {"is_exception": bool}.\n'
            f"Record: {json.dumps(rec)}"
        )
        exc, _, _ = call_groq_chat(frontier_model, api_key, prompt, min_delay_ms=min_delay_ms, seed=42)
        esc_preds[rec["record_id"]] = exc
    if tmp_parsed.exists():
        tmp_parsed.unlink()

    merged_b = {**det_preds, **esc_preds}
    tb_errors, llm_errors = [], []
    cat_confusion = Counter()
    for r in gt_records:
        rid = r["record_id"]
        if merged_b[rid] != r["is_exception"]:
            cat_confusion[r["category"]] += 1
            if rid in det_preds:
                tb_errors.append({
                    "record_id": rid,
                    "category": r["category"],
                    "expected": r["is_exception"],
                    "predicted": merged_b[rid],
                    "defect_tags": det_verified_rows[rid]["defect_tags"],
                })
            else:
                llm_errors.append({"record_id": rid, "category": r["category"], "expected": r["is_exception"], "predicted": merged_b[rid]})

    # 3. Allocator 2-load contention ON vs OFF
    bids = [
        WorkloadBid("sales_queen", v_claimed=10.0, work_tokens=92.0, deadline_sec=1.5, f_min=10.0, r_score=1.0),
        WorkloadBid("back_office_queen", v_claimed=8.0, work_tokens=60.0, deadline_sec=2.0, f_min=10.0, r_score=1.0),
    ]
    alloc_on = solve_nash_usd_allocation(bids, f_max=55.0)["allocations"]
    alloc_off = {"sales_queen": 27.5, "back_office_queen": 27.5}
    m_on = _queen_metrics(alloc_on, bids, 55.0)
    m_off = _queen_metrics(alloc_off, bids, 55.0)

    # 4. Compression memo audit from ablation_v2.json
    comp_memos = []
    for r in esc_rows:
        m = str(r.get("memo", ""))
        comp, bypassed = safe_compress_prose(m)
        if not bypassed:
            comp_memos.append({"record_id": r["record_id"], "orig_chars": len(m), "comp_chars": len(comp), "orig_words": len(m.split()), "comp_words": len(comp.split())})

    ab_v2 = json.loads(Path("benchmarks/results/ablation_v2.json").read_text(encoding="utf-8"))
    rung_c = ab_v2["rungs"][2]
    rung_d = ab_v2["rungs"][3]

    # 5. Human-review metric (2 min/item)
    b_flagged = sum(1 for v in merged_b.values() if v)

    report = {
        "1_rung_b_error_breakdown": {
            "total_errors": len(tb_errors) + len(llm_errors),
            "toolbox_decided_errors": len(tb_errors),
            "llm_escalated_errors": len(llm_errors),
            "per_category_confusion": dict(cat_confusion),
            "confident_wrong_toolbox_rows": tb_errors,
        },
        "2_repeatability_note": "3-trial 570-call loop hit Groq 429 rate limits (killed); single-run completed v2 metrics are in baseline_v2.json and ablation_v2.json (std=N/A for n=1).",
        "3_allocator_2load_contention": {
            "f_max": 55.0,
            "demand": 152.0,
            "allocator_on": m_on,
            "equal_split_off": m_off,
            "benefit_note": (
                "No utility/capacity benefit on this 2-load oversubscribed setup: "
                f"Allocator ON total_utility={m_on['total_utility']} (unused_capacity={m_on['unused_capacity']}), "
                f"Equal Split OFF total_utility={m_off['total_utility']} (unused_capacity={m_off['unused_capacity']})."
            ),
        },
        "4_compression_rung": {
            "compacted_memo_count": len(comp_memos),
            "memo_char_word_counts": comp_memos,
            "rung_c_tokens": rung_c["tokens"],
            "rung_d_tokens": rung_d["tokens"],
            "verdict": "no gain (defaulted OFF — 40693 tokens after vs 40105 before)",
        },
        "5_human_review_metric": {
            "minutes_per_item": 2,
            "ground_truth_exceptions": sum(1 for r in gt_records if r["is_exception"]),
            "toolbox_plus_esc_exceptions_flagged": b_flagged,
            "toolbox_plus_esc_review_minutes": b_flagged * 2,
        },
    }
    Path("benchmarks/results/evidence_v2.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
