"""v2 5-Step Ablation Harness on SYNTHETIC_BENCHMARK_V2_100 (~30% ambiguous rows escalated to Groq)."""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

from benchmarks.run_ablation import safe_compress_prose
from benchmarks.run_baseline import (
    _require_env,
    call_groq_chat,
    compute_list_price_usd,
    evaluate_predictions,
    load_env_file,
    load_written_rules,
)
from src.paths import ensure_toolbox_paths
from src.subsystems.allocator import WorkloadBid, solve_nash_usd_allocation

ensure_toolbox_paths()

from parse_normalize import run_parse_normalize
from verify_done_means import verify_receipts


def _run_llm_on_escalated(
    escalated: list[dict],
    rules: str,
    use_routing: bool,
    use_compression: bool,
    frontier_model: str,
    cheap_model: str,
    f_in: float,
    f_out: float,
    c_in: float,
    c_out: float,
    api_key: str,
    min_delay_ms: int,
) -> tuple[dict[str, bool], int, int, float, float, int]:
    preds: dict[str, bool] = {}
    tot_in = 0
    tot_out = 0
    usd = 0.0
    compressed_count = 0
    t0 = time.perf_counter()

    for rec in escalated:
        memo_text = str(rec.get("memo", ""))
        if use_compression and memo_text:
            memo_text, bypassed = safe_compress_prose(memo_text)
            if not bypassed:
                compressed_count += 1
        rec_view = dict(rec)
        rec_view["memo"] = memo_text

        is_high_risk = float(rec.get("total", 0.0)) >= 250.0 or "spike" in memo_text.lower()
        model = frontier_model if (not use_routing or is_high_risk) else cheap_model
        p_in, p_out = (f_in, f_out) if model == frontier_model else (c_in, c_out)

        prompt = (
            f"{rules}\n\n"
            "This row was escalated by deterministic toolbox/ as ambiguous. "
            'Classify whether it is an exception. Return JSON {"is_exception": bool}.\n'
            f"Record: {json.dumps(rec_view)}"
        )
        is_exc, tok_in, tok_out = call_groq_chat(model, api_key, prompt, min_delay_ms=min_delay_ms)
        preds[rec["record_id"]] = is_exc
        tot_in += tok_in
        tot_out += tok_out
        usd += compute_list_price_usd(tok_in, tok_out, p_in, p_out)

    return preds, tot_in, tot_out, round(usd, 6), round(time.perf_counter() - t0, 3), compressed_count


def run_ablation_v2(
    workspace_dir: Path = Path("workspace/finance-ops-v2"),
    output_dir: Path = Path("benchmarks/results"),
    limit: int | None = None,
) -> dict:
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

    gt = json.loads((workspace_dir / "ground_truth.json").read_text(encoding="utf-8"))["records"]
    if limit is not None:
        gt = gt[:limit]
    gt_ids = {r["record_id"] for r in gt}

    baseline_v2_path = output_dir / "baseline_v2.json"
    baseline = json.loads(baseline_v2_path.read_text(encoding="utf-8")) if baseline_v2_path.exists() else {}

    rung_a = {
        "rung": "a_baseline_fair",
        "label": f"Fair Unthrottled Largest Groq Baseline ({frontier_model})",
        "status": baseline.get("status", "missing"),
        "cost_usd_list_price_estimate": baseline.get("cost_usd_list_price_estimate", 0.0),
        "cost_label": "list-price estimate",
        "tokens": baseline.get("tokens_in", 0) + baseline.get("tokens_out", 0),
        "latency_sec": baseline.get("wall_clock_sec", 0.0),
        "accuracy": baseline.get("accuracy"),
    }

    parsed_path = output_dir / "_tmp_v2_parsed.json"
    parsed_all = run_parse_normalize(workspace_dir / "inputs" / "receipts.json", parsed_path)
    parsed = [r for r in parsed_all if r["record_id"] in gt_ids]
    det_rows = [r for r in parsed if not r["needs_llm"]]
    esc_rows = [r for r in parsed if r["needs_llm"]]

    det_verified = {v["record_id"]: (not v["passed"]) for v in verify_receipts(det_rows)}

    # (b) + toolbox/ ($0.00 deterministic on 70%, FRONTIER_MODEL on ~30% escalated)
    preds_b, in_b, out_b, usd_b, lat_b, _ = _run_llm_on_escalated(
        esc_rows, rules, False, False, frontier_model, cheap_model, f_in, f_out, c_in, c_out, api_key, min_delay_ms
    )
    acc_b = evaluate_predictions({**det_verified, **preds_b}, gt)["accuracy"]
    rung_b = {
        "rung": "b_plus_toolbox_escalation",
        "label": f"+ toolbox/ ($0.00 on {len(det_rows)} rows, LLM on {len(esc_rows)} escalated)",
        "status": "completed",
        "cost_usd_list_price_estimate": usd_b,
        "cost_label": "list-price estimate",
        "tokens": in_b + out_b,
        "latency_sec": lat_b,
        "accuracy": acc_b,
    }

    # (c) + Model-tier routing (CHEAP_MODEL vs FRONTIER_MODEL on escalated)
    preds_c, in_c, out_c, usd_c, lat_c, _ = _run_llm_on_escalated(
        esc_rows, rules, True, False, frontier_model, cheap_model, f_in, f_out, c_in, c_out, api_key, min_delay_ms
    )
    acc_c = evaluate_predictions({**det_verified, **preds_c}, gt)["accuracy"]
    rung_c = {
        "rung": "c_plus_tier_routing",
        "label": f"+ Model-tier routing ({cheap_model} vs {frontier_model})",
        "status": "completed",
        "cost_usd_list_price_estimate": usd_c,
        "cost_label": "list-price estimate",
        "tokens": in_c + out_c,
        "latency_sec": lat_c,
        "accuracy": acc_c,
    }

    # (d) + Prose compression (strictly bypassing numbers, dates, currencies, IDs, SQL, JSON)
    preds_d, in_d, out_d, usd_d, lat_d, comp_cnt = _run_llm_on_escalated(
        esc_rows, rules, True, True, frontier_model, cheap_model, f_in, f_out, c_in, c_out, api_key, min_delay_ms
    )
    acc_d = evaluate_predictions({**det_verified, **preds_d}, gt)["accuracy"]
    rung_d = {
        "rung": "d_plus_compression",
        "label": f"+ Prose compression ({comp_cnt} memos compacted, bypass guarded)",
        "status": "completed",
        "cost_usd_list_price_estimate": usd_d,
        "cost_label": "list-price estimate",
        "tokens": in_d + out_d,
        "latency_sec": lat_d,
        "accuracy": acc_d,
    }

    # (e) + Nash Allocator ON vs OFF under 2-load contention (Back Office vs Sales Queen, F_max=55 vs 152 demand)
    two_load_bids = [
        WorkloadBid("sales_queen", v_claimed=10.0, work_tokens=92.0, deadline_sec=1.5, f_min=10.0, r_score=1.0),
        WorkloadBid("back_office_queen", v_claimed=8.0, work_tokens=60.0, deadline_sec=2.0, f_min=10.0, r_score=1.0),
    ]
    alloc_on = solve_nash_usd_allocation(two_load_bids, f_max=55.0)
    # Equal split OFF baseline under 2-load contention: 27.5 / 27.5 vs Nash allocation
    rung_e = {
        "rung": "e_plus_allocator_2load",
        "label": "+ Nash Allocator ON vs OFF (2-load contention F_max=55 vs 152)",
        "status": "completed",
        "cost_usd_list_price_estimate": usd_d,
        "cost_label": "list-price estimate",
        "tokens": in_d + out_d,
        "latency_sec": lat_d,
        "accuracy": acc_d,
        "allocator_on": alloc_on["allocations"],
        "allocator_off_equal_split": {"sales_queen": 27.5, "back_office_queen": 27.5},
    }

    rungs = [rung_a, rung_b, rung_c, rung_d, rung_e]
    report = {"benchmark": "SYNTHETIC_BENCHMARK_V2_100", "escalated_count": len(esc_rows), "rungs": rungs}
    (output_dir / "ablation_v2.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    md_lines = [
        "# Stage 2 v2 Ablation Report (`SYNTHETIC_BENCHMARK_V2_100` — 30% Ambiguous)",
        "",
        "> **Note:** Fair baseline = largest Groq model (`FRONTIER_MODEL`) given identical written `RULES`. All USD costs are **list-price estimates**.",
        "",
        "| Rung | Status | USD (list-price estimate) | Tokens | Latency (s) | Accuracy |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for r in rungs:
        acc_str = f"{r['accuracy']:.4f}" if r["accuracy"] is not None else "N/A"
        md_lines.append(
            f"| {r['label']} | `{r['status']}` | ${r['cost_usd_list_price_estimate']:.6f} | {r['tokens']} | {r['latency_sec']:.3f} | {acc_str} |"
        )
    (output_dir / "ablation_v2_report.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    if parsed_path.exists():
        parsed_path.unlink()
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()
    print(json.dumps(run_ablation_v2(limit=args.limit), indent=2))
