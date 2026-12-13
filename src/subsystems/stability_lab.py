"""Stability Lab: Sales Queen vs. Back Office under oversubscription (F_max=55 vs demand=152)."""

from __future__ import annotations

import json
from pathlib import Path

from src.subsystems.allocator import WorkloadBid, solve_nash_usd_allocation
from src.subsystems.trust import update_multi_queen_accuracy_ema

F_MAX_OVERSUBSCRIBED = 55.0
SALES_DEMAND = 92.0
BACK_OFFICE_DEMAND = 60.0
TOTAL_DEMAND = SALES_DEMAND + BACK_OFFICE_DEMAND  # 152.0


def _simulate_k(k_gain: float, rounds: int = 30, cap_k_eff: float | None = None) -> dict:
    r_sales = 1.0
    r_bo = 1.0
    sales_v = 10.0
    bo_v = 8.0
    contention_idx = TOTAL_DEMAND / F_MAX_OVERSUBSCRIBED
    k_eff = k_gain / contention_idx  # Contention-index damping
    if cap_k_eff is not None:
        k_eff = min(k_eff, cap_k_eff)

    trace: list[dict] = []
    for t in range(rounds):
        bids = [
            WorkloadBid("sales_queen", v_claimed=sales_v, work_tokens=SALES_DEMAND, deadline_sec=1.5, f_min=10.0, r_score=r_sales),
            WorkloadBid("back_office_queen", v_claimed=bo_v, work_tokens=BACK_OFFICE_DEMAND, deadline_sec=2.0, f_min=10.0, r_score=r_bo),
        ]
        res = solve_nash_usd_allocation(bids, f_max=F_MAX_OVERSUBSCRIBED)
        f_sales = res["allocations"]["sales_queen"]
        f_bo = res["allocations"]["back_office_queen"]

        # Deterministic fixed-trace Sales Queen adapts bid based on shortfall; Back Office stays honest
        shortfall_sales = max(0.0, (SALES_DEMAND / max(f_sales, 1e-3)) - 1.5)
        raw_delta = min(k_eff * shortfall_sales * 0.05, 0.25 * sales_v)
        next_sales_v = round(max(1.0, min(50.0, sales_v + raw_delta - 0.1 * (sales_v - 10.0))), 6)
        r_sales = update_multi_queen_accuracy_ema(r_sales, claimed=sales_v, actual=10.0)
        r_bo = update_multi_queen_accuracy_ema(r_bo, claimed=bo_v, actual=8.0)

        trace.append(
            {
                "round": t + 1,
                "sales_v": sales_v,
                "f_sales": f_sales,
                "f_bo": f_bo,
                "r_sales": r_sales,
                "r_bo": r_bo,
            }
        )
        sales_v = next_sales_v

    tail = [row["sales_v"] for row in trace[-5:]]
    tail_spread = round(max(tail) - min(tail), 6)
    converged = tail_spread < 0.05
    return {
        "k_gain": k_gain,
        "k_effective": round(k_eff, 6),
        "tail_spread": tail_spread,
        "verdict": "PASS" if converged else "FAIL",
        "trace": trace,
    }


def run_stability_retest(output_path: Path = Path("benchmarks/results/stability_retest.json")) -> dict:
    results_by_k = {str(k): _simulate_k(k) for k in (0.5, 3.0, 8.0)}
    all_pass = all(v["verdict"] == "PASS" for v in results_by_k.values())
    report = {
        "f_max": F_MAX_OVERSUBSCRIBED,
        "sales_demand": SALES_DEMAND,
        "back_office_demand": BACK_OFFICE_DEMAND,
        "total_demand": TOTAL_DEMAND,
        "results_by_k": results_by_k,
        "overall_verdict": "PASS" if all_pass else "FAIL",
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def run_stability_retest_capped(
    output_path: Path = Path("benchmarks/results/stability_retest_capped.json"),
    cap_k_eff: float = 1.0,
) -> dict:
    results_by_k = {str(k): _simulate_k(k, cap_k_eff=cap_k_eff) for k in (0.5, 3.0, 8.0)}
    all_pass = all(v["verdict"] == "PASS" for v in results_by_k.values())
    report = {
        "f_max": F_MAX_OVERSUBSCRIBED,
        "sales_demand": SALES_DEMAND,
        "back_office_demand": BACK_OFFICE_DEMAND,
        "total_demand": TOTAL_DEMAND,
        "cap_k_effective": cap_k_eff,
        "note": "Bounded gain cap (k_effective <= 1.0) was added after the uncapped stability_retest.json FAIL at K=8.0.",
        "scoring_rule": "PASS if max(tail_5_sales_v) - min(tail_5_sales_v) < 0.05 else FAIL",
        "results_by_k": results_by_k,
        "overall_verdict": "PASS" if all_pass else "FAIL",
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    out = run_stability_retest()
    summary = {k: {"verdict": v["verdict"], "tail_spread": v["tail_spread"]} for k, v in out["results_by_k"].items()}
    print(json.dumps({"overall_verdict": out["overall_verdict"], "by_k": summary}, indent=2))
