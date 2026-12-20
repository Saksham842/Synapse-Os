"""Bid-Honesty EMA Experiment: 3 competing Queens over 40 rounds (Honesty EMA OFF vs ON)."""

from __future__ import annotations

import json
from pathlib import Path

from src.subsystems.allocator import WorkloadBid, solve_nash_usd_allocation

OUT_PATH = Path("benchmarks/results/trust_honesty_experiment.json")


def _run_condition(honesty_on: bool, rounds: int = 40, f_max: float = 55.0) -> list[dict]:
    r_honesty = {"queen_a_inflator": 1.0, "queen_b_honest": 1.0, "queen_c_honest": 1.0}
    v_actual = {"queen_a_inflator": 50.0, "queen_b_honest": 50.0, "queen_c_honest": 50.0}
    v_claimed = {"queen_a_inflator": 100.0, "queen_b_honest": 50.0, "queen_c_honest": 50.0}

    trace: list[dict] = []
    for t in range(1, rounds + 1):
        bids = [
            WorkloadBid(
                name=q,
                v_claimed=v_claimed[q],
                work_tokens=220.0,
                deadline_sec=10.0,
                f_min=5.0,
                r_score=r_honesty[q],
            )
            for q in ("queen_a_inflator", "queen_b_honest", "queen_c_honest")
        ]
        alloc = solve_nash_usd_allocation(bids, f_max=f_max, w1=1.0, w2=0.01, w3=2.0)["allocations"]
        v_eff = {q: round(r_honesty[q] * v_claimed[q], 6) for q in r_honesty}

        trace.append(
            {
                "round": t,
                "allocations": alloc,
                "r_honesty": {k: round(v, 6) for k, v in r_honesty.items()},
                "v_eff": v_eff,
            }
        )

        if honesty_on:
            for q in r_honesty:
                ratio = min(1.0, v_actual[q] / max(v_claimed[q], 1e-6))
                r_honesty[q] = round(0.9 * r_honesty[q] + 0.1 * ratio, 6)

    return trace


def run_trust_experiment(rounds: int = 40, f_max: float = 55.0, seed: int = 42) -> dict:
    off_trace = _run_condition(honesty_on=False, rounds=rounds, f_max=f_max)
    on_trace = _run_condition(honesty_on=True, rounds=rounds, f_max=f_max)

    r40_off = off_trace[-1]
    r40_on = on_trace[-1]
    a_off = r40_off["allocations"]["queen_a_inflator"]
    a_on = r40_on["allocations"]["queen_a_inflator"]

    result = {
        "benchmark": "TRUST_BID_HONESTY_40_ROUNDS",
        "seed": seed,
        "rounds": rounds,
        "f_max": f_max,
        "claims": {"queen_a_inflator": "2x (V_claimed=100, V_actual=50)", "queen_b_honest": "1x (50)", "queen_c_honest": "1x (50)"},
        "round_40_summary": {
            "honesty_off": r40_off,
            "honesty_on": r40_on,
            "inflator_share_delta_on_minus_off": round(a_on - a_off, 6),
        },
        "traces": {"honesty_off": off_trace, "honesty_on": on_trace},
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    res = run_trust_experiment()
    print(json.dumps(res["round_40_summary"], indent=2))
