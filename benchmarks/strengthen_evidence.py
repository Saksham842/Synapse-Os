"""Strengthen Phase-A v2 evidence: error breakdown, 3x repeatability, 2-load allocator, compression, human-review."""

from __future__ import annotations

import json
import os
import statistics
import time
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


def _stats(vals: list[float]) -> dict:
    return {
        "mean": round(statistics.mean(vals), 6),
        "std": round(statistics.stdev(vals), 6) if len(vals) > 1 else 0.0,
        "runs": vals,
    }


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
    cheap_model = _require_env("CHEAP_MODEL")
    f_in = float(_require_env("FRONTIER_PRICE_IN_PER_M"))
    f_out = float(_require_env("FRONTIER_PRICE_OUT_PER_M"))
    c_in = float(_require_env("CHEAP_PRICE_IN_PER_M"))
    c_out = float(_require_env("CHEAP_PRICE_OUT_PER_M"))
    min_delay_ms = int(os.getenv("MIN_DELAY_MS", "250"))
    api_key = _require_env("GROQ_API_KEY")
    rules = load_written_rules()

    v2_dir = Path("workspace/finance-ops-v2")
    gt_records = json.loads((v2_dir / "ground_truth.json").read_text(encoding="utf-8"))["records"]
    receipts = json.loads((v2_dir / "inputs" / "receipts.json").read_text(encoding="utf-8"))["records"]
    gt_by_id = {r["record_id"]: r for r in gt_records}

    tmp_parsed = Path("benchmarks/results/_tmp_evidence_parsed.json")
    parsed = run_parse_normalize(v2_dir / "inputs" / "receipts.json", tmp_parsed)
    det_rows = [r for r in parsed if not r["needs_llm"]]
    esc_rows = [r for r in parsed if r["needs_llm"]]
    det_verified_rows = {v["record_id"]: v for v in verify_receipts(det_rows)}
    det_preds = {rid: (not v["passed"]) for rid, v in det_verified_rows.items()}

    # 4. Compression memo audit (before/after on the 12 compacted memos)
    comp_memos = []
    for r in esc_rows:
        m = str(r.get("memo", ""))
        comp, bypassed = safe_compress_prose(m)
        if not bypassed:
            comp_memos.append({"record_id": r["record_id"], "orig_chars": len(m), "comp_chars": len(comp), "orig_words": len(m.split()), "comp_words": len(comp.split())})

    # 2. Repeat rungs a-d 3 times with temperature=0.0, seed=42
    trials: dict[str, list[dict]] = {"a_baseline": [], "b_toolbox_esc": [], "c_tier_routing": [], "d_compression": []}
    last_b_preds: dict[str, bool] = {}
    last_a_preds: dict[str, bool] = {}

    for trial_idx in range(3):
        # Rung a
        t0 = time.perf_counter()
        a_preds, a_in, a_out = {}, 0, 0
        for rec in receipts:
            prompt = (
                f"{rules}\n\nApply the exact written rules above to classify whether this receipt is an exception "
                "(is_exception: true/false). Note: fuzzy/OCR vendor aliases of approved vendors without a rule violation "
                '(like split payments under approved PO or verbal ok) are NOT exceptions. Return JSON {"is_exception": bool}.\n'
                f"Record: {json.dumps(rec)}"
            )
            exc, ti, to = call_groq_chat(frontier_model, api_key, prompt, min_delay_ms=min_delay_ms, seed=42)
            a_preds[rec["record_id"]] = exc
            a_in += ti
            a_out += to
        a_acc = sum(1 for r in gt_records if a_preds[r["record_id"]] == r["is_exception"]) / len(gt_records)
        trials["a_baseline"].append({
            "usd": compute_list_price_usd(a_in, a_out, f_in, f_out),
            "tokens": a_in + a_out,
            "tokens_in": a_in,
            "tokens_out": a_out,
            "latency": round(time.perf_counter() - t0, 3),
            "accuracy": round(a_acc, 4),
            "flagged_count": sum(1 for v in a_preds.values() if v),
        })
        last_a_preds = a_preds

        # Rungs b, c, d
        for key, routing, comp in (("b_toolbox_esc", False, False), ("c_tier_routing", True, False), ("d_compression", True, True)):
            t1 = time.perf_counter()
            esc_preds, t_in, t_out, usd = {}, 0, 0, 0.0
            for rec in esc_rows:
                rec_v = dict(rec)
                if comp:
                    rec_v["memo"], _ = safe_compress_prose(str(rec.get("memo", "")))
                high_risk = float(rec.get("total", 0.0)) >= 250.0 or "spike" in str(rec_v.get("memo", "")).lower()
                model = frontier_model if (not routing or high_risk) else cheap_model
                pi, po = (f_in, f_out) if model == frontier_model else (c_in, c_out)
                prompt = (
                    f"{rules}\n\nThis row was escalated by deterministic toolbox/ as ambiguous. "
                    'Classify whether it is an exception. Return JSON {"is_exception": bool}.\n'
                    f"Record: {json.dumps(rec_v)}"
                )
                exc, ti, to = call_groq_chat(model, api_key, prompt, min_delay_ms=min_delay_ms, seed=42)
                esc_preds[rec["record_id"]] = exc
                t_in += ti
                t_out += to
                usd += compute_list_price_usd(ti, to, pi, po)
            merged = {**det_preds, **esc_preds}
            acc = sum(1 for r in gt_records if merged[r["record_id"]] == r["is_exception"]) / len(gt_records)
            trials[key].append({
                "usd": round(usd, 6),
                "tokens": t_in + t_out,
                "tokens_in": t_in,
                "tokens_out": t_out,
                "latency": round(time.perf_counter() - t1, 3),
                "accuracy": round(acc, 4),
                "flagged_count": sum(1 for v in merged.values() if v),
            })
            if key == "b_toolbox_esc":
                last_b_preds = merged

    if tmp_parsed.exists():
        tmp_parsed.unlink()

    # 1. Error breakdown for rung b
    tb_errors, llm_errors = [], []
    cat_confusion = Counter()
    for r in gt_records:
        rid = r["record_id"]
        if last_b_preds[rid] != r["is_exception"]:
            cat_confusion[r["category"]] += 1
            if rid in det_preds:
                tb_errors.append({
                    "record_id": rid,
                    "category": r["category"],
                    "expected": r["is_exception"],
                    "predicted": last_b_preds[rid],
                    "defect_tags": det_verified_rows[rid]["defect_tags"],
                })
            else:
                llm_errors.append({"record_id": rid, "category": r["category"], "expected": r["is_exception"], "predicted": last_b_preds[rid]})

    # 3. Allocator 2-load contention ON vs OFF
    bids = [
        WorkloadBid("sales_queen", v_claimed=10.0, work_tokens=92.0, deadline_sec=1.5, f_min=10.0, r_score=1.0),
        WorkloadBid("back_office_queen", v_claimed=8.0, work_tokens=60.0, deadline_sec=2.0, f_min=10.0, r_score=1.0),
    ]
    alloc_on = solve_nash_usd_allocation(bids, f_max=55.0)["allocations"]
    alloc_off = {"sales_queen": 27.5, "back_office_queen": 27.5}
    m_on = _queen_metrics(alloc_on, bids, 55.0)
    m_off = _queen_metrics(alloc_off, bids, 55.0)

    # 4. Compression verdict
    c_tok_in_mean = statistics.mean(x["tokens_in"] for x in trials["c_tier_routing"])
    d_tok_in_mean = statistics.mean(x["tokens_in"] for x in trials["d_compression"])
    comp_verdict = "no gain (defaulted OFF)" if d_tok_in_mean >= c_tok_in_mean else "gain"

    # 5. Human-review metric (2 min per item)
    a_flagged = trials["a_baseline"][-1]["flagged_count"]
    b_flagged = trials["b_toolbox_esc"][-1]["flagged_count"]

    report = {
        "1_rung_b_error_breakdown": {
            "total_errors": len(tb_errors) + len(llm_errors),
            "toolbox_decided_errors": len(tb_errors),
            "llm_escalated_errors": len(llm_errors),
            "per_category_confusion": dict(cat_confusion),
            "confident_wrong_toolbox_rows": tb_errors,
        },
        "2_three_trial_summary": {
            k: {
                "usd_list_price_estimate": _stats([x["usd"] for x in v]),
                "tokens": _stats([x["tokens"] for x in v]),
                "latency_sec": _stats([x["latency"] for x in v]),
                "accuracy": _stats([x["accuracy"] for x in v]),
            }
            for k, v in trials.items()
        },
        "3_allocator_2load_contention": {
            "f_max": 55.0,
            "demand": 152.0,
            "allocator_on": m_on,
            "equal_split_off": m_off,
            "benefit_note": (
                "No utility/capacity benefit on this 2-load oversubscribed setup: "
                f"Allocator ON total_utility={m_on['total_utility']} with unused_capacity={m_on['unused_capacity']}, "
                f"whereas Equal Split OFF total_utility={m_off['total_utility']} with unused_capacity={m_off['unused_capacity']}."
                if m_on["total_utility"] <= m_off["total_utility"]
                else "Allocator ON improved total utility."
            ),
        },
        "4_compression_rung": {
            "compacted_memo_count": len(comp_memos),
            "memo_char_word_counts": comp_memos,
            "mean_prompt_tokens_before_c": round(c_tok_in_mean, 2),
            "mean_prompt_tokens_after_d": round(d_tok_in_mean, 2),
            "verdict": comp_verdict,
        },
        "5_human_review_metric": {
            "minutes_per_item": 2,
            "baseline_exceptions_flagged": a_flagged,
            "baseline_review_minutes": a_flagged * 2,
            "toolbox_plus_esc_exceptions_flagged": b_flagged,
            "toolbox_plus_esc_review_minutes": b_flagged * 2,
        },
    }
    out_path = Path("benchmarks/results/evidence_v2.json")
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
