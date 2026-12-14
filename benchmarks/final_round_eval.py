"""Final round evaluation: v4 hold-out recall/accuracy + 5-queen heterogeneous & proportional allocator."""

from __future__ import annotations

import json
import os
from collections import Counter
from pathlib import Path

from benchmarks.run_baseline import _require_env, call_groq_chat, load_env_file, load_written_rules
from src.paths import ensure_toolbox_paths
from src.subsystems.allocator import WorkloadBid, solve_nash_usd_allocation

ensure_toolbox_paths()

from parse_normalize import normalize_receipt
from verify_done_means import verify_receipts


def _eval_alloc(allocs: dict[str, float], bids: list[WorkloadBid], f_max: float, w2: float = 0.01, w3: float = 2.0) -> dict:
    cost = sum(w2 * (allocs[b.name] ** 2) for b in bids)
    lateness = sum(max(0.0, (b.work_tokens / max(allocs[b.name], 1e-6)) - b.deadline_sec) for b in bids)
    starved = sum(1 for b in bids if allocs[b.name] < b.f_min - 1e-4)
    unused = f_max - sum(allocs.values())
    return {
        "allocations": {k: round(v, 4) for k, v in allocs.items()},
        "cost": round(cost, 4),
        "lateness": round(lateness, 4),
        "starvation": starved,
        "unused_capacity": round(unused, 4),
    }


def main() -> None:
    load_env_file()
    m120 = _require_env("FRONTIER_MODEL")
    api_key = _require_env("GROQ_API_KEY")
    min_delay_ms = int(os.getenv("MIN_DELAY_MS", "250"))
    rules = load_written_rules()

    # 3. v4 hold-out escalation recall and final accuracy
    v4_recs = json.loads(Path("workspace/finance-ops-v4/inputs/receipts.json").read_text(encoding="utf-8"))["records"]
    v4_gt = json.loads(Path("workspace/finance-ops-v4/ground_truth.json").read_text(encoding="utf-8"))["records"]
    v4_gt_by_id = {r["record_id"]: r for r in v4_gt}

    norms = [normalize_receipt(r) for r in v4_recs]
    det_rows = [n for n in norms if not n["needs_llm"]]
    esc_rows = [n for n in norms if n["needs_llm"]]

    det_preds = {v["record_id"]: (not v["passed"]) for v in verify_receipts(det_rows)}
    esc_preds: dict[str, bool] = {}
    for rec in esc_rows:
        prompt = (
            f"{rules}\n\nThis row was escalated by deterministic toolbox/ as ambiguous. "
            'Classify whether it is an exception. Return JSON {"is_exception": bool}.\n'
            f"Record: {json.dumps(rec)}"
        )
        exc, _, _ = call_groq_chat(m120, api_key, prompt, min_delay_ms=min_delay_ms, seed=42)
        esc_preds[rec["record_id"]] = exc

    merged = {**det_preds, **esc_preds}
    noisy_total = sum(1 for g in v4_gt if g["is_novel_noisy"])
    esc_tp = sum(1 for n in esc_rows if v4_gt_by_id[n["record_id"]]["is_novel_noisy"])
    missed = Counter(
        v4_gt_by_id[n["record_id"]]["noise_type"]
        for n in det_rows
        if v4_gt_by_id[n["record_id"]]["is_novel_noisy"]
    )
    final_acc = sum(1 for g in v4_gt if merged[g["record_id"]] == g["is_exception"]) / len(v4_gt)

    # 4. 5-queen heterogeneous case + proportional-to-demand baseline
    f_max = 55.0
    bids5 = [
        WorkloadBid("sales_queen", v_claimed=12.0, work_tokens=40.0, deadline_sec=1.0, f_min=2.0, r_score=1.0),
        WorkloadBid("deals_queen", v_claimed=10.0, work_tokens=35.0, deadline_sec=1.2, f_min=2.0, r_score=1.0),
        WorkloadBid("marketing_queen", v_claimed=6.0, work_tokens=25.0, deadline_sec=1.8, f_min=2.0, r_score=1.0),
        WorkloadBid("back_office_queen", v_claimed=8.0, work_tokens=30.0, deadline_sec=2.0, f_min=2.0, r_score=1.0),
        WorkloadBid("customer_queen", v_claimed=4.0, work_tokens=15.0, deadline_sec=3.0, f_min=2.0, r_score=1.0),
    ]
    total_w = sum(b.work_tokens for b in bids5)
    equal_5 = {b.name: f_max / len(bids5) for b in bids5}
    prop_5 = {b.name: f_max * (b.work_tokens / total_w) for b in bids5}
    # FCFS greedy in order, reserving f_min=2.0 for remaining queens
    fcfs_5 = {"sales_queen": 40.0, "deals_queen": 9.0, "marketing_queen": 2.0, "back_office_queen": 2.0, "customer_queen": 2.0}
    nash_5 = solve_nash_usd_allocation(bids5, f_max=f_max, w1=1.0, w2=0.01, w3=2.0)["allocations"]

    m_nash = _eval_alloc(nash_5, bids5, f_max)
    m_eq = _eval_alloc(equal_5, bids5, f_max)
    m_prop = _eval_alloc(prop_5, bids5, f_max)
    m_fcfs = _eval_alloc(fcfs_5, bids5, f_max)

    out = {
        "3_v4_holdout": {
            "total_records": len(v4_recs),
            "novel_noisy_records": noisy_total,
            "escalated_count": len(esc_rows),
            "escalation_recall_on_novel": round(esc_tp / noisy_total, 4),
            "missed_by_noise_type": dict(missed),
            "final_accuracy_on_v4": round(final_acc, 4),
        },
        "4_five_queen_heterogeneous": {
            "f_max": f_max,
            "total_demand": total_w,
            "nash": m_nash,
            "equal_split": m_eq,
            "proportional_to_demand": m_prop,
            "fcfs_greedy": m_fcfs,
            "nash_dominates_equal_on_both": m_nash["cost"] < m_eq["cost"] and m_nash["lateness"] < m_eq["lateness"],
            "nash_dominates_proportional_on_both": m_nash["cost"] < m_prop["cost"] and m_nash["lateness"] < m_prop["lateness"],
            "nash_dominates_fcfs_on_both": m_nash["cost"] < m_fcfs["cost"] and m_nash["lateness"] < m_fcfs["lateness"],
        },
    }
    Path("benchmarks/results/final_round.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
