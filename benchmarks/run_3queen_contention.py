"""Live 3-Queen Contention Benchmark: Nash vs Equal Split vs Proportional vs FCFS (300-run MC + optional Groq --limit)."""

from __future__ import annotations

import argparse
import json
import math
import random
from pathlib import Path

from src.subsystems.allocator import WorkloadBid, solve_nash_usd_allocation
from src.subsystems.multi_queen_coordinator import run_multi_queen_cycle

OUT_PATH = Path("benchmarks/results/phase_c_3queen_contention.json")


def _eval_policy(bids: list[WorkloadBid], alloc: dict[str, float], w2: float = 0.01, w3: float = 2.0) -> tuple[float, float]:
    cost = sum(w2 * (alloc[b.name] ** 2) for b in bids)
    lateness = sum(w3 * max(0.0, b.work_tokens / max(alloc[b.name], 1e-6) - b.deadline_sec) for b in bids)
    return round(cost, 6), round(lateness, 6)


def _mean_ci95(vals: list[float]) -> dict:
    n = len(vals)
    mu = sum(vals) / n
    var = sum((x - mu) ** 2 for x in vals) / max(n - 1, 1)
    half = 1.96 * math.sqrt(var) / math.sqrt(n)
    return {"mean": round(mu, 4), "ci95": [round(mu - half, 4), round(mu + half, 4)]}


def run_3queen_contention(instances: int = 300, seed: int = 42, f_max: float = 55.0, limit: int = 0) -> dict:
    rng = random.Random(seed)
    policies = ("nash", "equal", "proportional", "fcfs")
    costs: dict[str, list[float]] = {p: [] for p in policies}
    lateness: dict[str, list[float]] = {p: [] for p in policies}

    for _ in range(instances):
        bids = [
            WorkloadBid("back_office", rng.uniform(70, 130), rng.uniform(220, 340), rng.uniform(10, 14), f_min=5.0, r_score=rng.uniform(0.75, 1.0)),
            WorkloadBid("sales_ops", rng.uniform(40, 90), rng.uniform(140, 240), rng.uniform(8, 12), f_min=5.0, r_score=rng.uniform(0.75, 1.0)),
            WorkloadBid("marketing_ops", rng.uniform(40, 90), rng.uniform(130, 220), rng.uniform(8, 12), f_min=5.0, r_score=rng.uniform(0.75, 1.0)),
        ]
        nash_alloc = solve_nash_usd_allocation(bids, f_max=f_max)["allocations"]

        eq_share = f_max / len(bids)
        eq_alloc = {b.name: eq_share for b in bids}

        demands = [b.work_tokens / max(b.deadline_sec, 1e-3) for b in bids]
        tot_d = sum(demands) or 1.0
        prop_alloc = {b.name: max(b.f_min, f_max * (d / tot_d)) for b, d in zip(bids, demands)}
        # Normalize proportional to <= f_max
        p_sum = sum(prop_alloc.values())
        if p_sum > f_max:
            prop_alloc = {k: v * (f_max / p_sum) for k, v in prop_alloc.items()}

        rem = f_max - sum(b.f_min for b in bids)
        fcfs_alloc = {b.name: b.f_min for b in bids}
        for b, d in zip(bids, demands):
            give = min(rem, max(0.0, d - b.f_min))
            fcfs_alloc[b.name] += give
            rem -= give

        for name, al in (("nash", nash_alloc), ("equal", eq_alloc), ("proportional", prop_alloc), ("fcfs", fcfs_alloc)):
            c, l = _eval_policy(bids, al)
            costs[name].append(c)
            lateness[name].append(l)

    live_cycle = run_multi_queen_cycle(f_max=f_max)

    summary = {p: {"cost": _mean_ci95(costs[p]), "lateness": _mean_ci95(lateness[p])} for p in policies}
    beats_both = {
        opp: round(sum(1 for i in range(instances) if costs["nash"][i] <= costs[opp][i] and lateness["nash"][i] <= lateness[opp][i]) / instances, 4)
        for opp in ("equal", "proportional", "fcfs")
    }
    honest_notes = []
    for opp in ("equal", "proportional", "fcfs"):
        if summary[opp]["cost"]["mean"] < summary["nash"]["cost"]["mean"]:
            honest_notes.append(f"{opp} achieves lower mean quadratic cost ({summary[opp]['cost']['mean']} vs {summary['nash']['cost']['mean']})")
        if summary[opp]["lateness"]["mean"] < summary["nash"]["lateness"]["mean"]:
            honest_notes.append(f"{opp} achieves lower mean lateness ({summary[opp]['lateness']['mean']} vs {summary['nash']['lateness']['mean']})")

    result = {
        "benchmark": "PHASE_C_3QUEEN_CONTENTION",
        "instances": instances,
        "seed": seed,
        "f_max": f_max,
        "groq_limit": limit,
        "summary": summary,
        "nash_beats_both_cost_and_lateness": beats_both,
        "honest_notes": honest_notes,
        "live_3queen_cycle": {
            "f_max": live_cycle["f_max"],
            "allocations": live_cycle["allocator"]["allocations"],
            "handoff_verified": live_cycle["handoff_verified"],
        },
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--instances", type=int, default=300)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()
    print(json.dumps(run_3queen_contention(instances=args.instances, seed=args.seed, limit=args.limit), indent=2))
