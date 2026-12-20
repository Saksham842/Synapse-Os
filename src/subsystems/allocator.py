"""Phase-A Real-USD Nash Bargaining Allocator (CVXPY)."""

from __future__ import annotations

import logging
from dataclasses import dataclass

import cvxpy as cp

logger = logging.getLogger("synapseos.allocator")


@dataclass(frozen=True)
class WorkloadBid:
    name: str
    v_claimed: float
    work_tokens: float
    deadline_sec: float
    f_min: float = 1.0
    r_score: float = 1.0


def _equal_split(bids: list[WorkloadBid], f_max: float, reason: str) -> dict:
    n = len(bids)
    share = round(f_max / n, 6) if n else 0.0
    logger.warning("Nash allocator equal-split fallback (%s): f_max=%.4f, n=%d", reason, f_max, n)
    return {
        "allocations": {b.name: share for b in bids},
        "fallback_used": True,
        "fallback_reason": reason,
        "f_max": f_max,
    }


def solve_nash_usd_allocation(
    bids: list[WorkloadBid],
    f_max: float,
    w1: float = 1.0,
    w2: float = 0.01,
    w3: float = 2.0,
) -> dict:
    if not bids:
        return {"allocations": {}, "fallback_used": False, "fallback_reason": None, "f_max": f_max}

    if sum(b.f_min for b in bids) > f_max:
        return _equal_split(bids, f_max, "f_min_infeasible")

    n = len(bids)
    f = cp.Variable(n, pos=True)
    constraints = [cp.sum(f) <= f_max] + [f[i] >= bids[i].f_min for i in range(n)]

    # Disagreement point d_i anchored below minimum feasible utility so log(U_i - d_i) > 0
    utilities = []
    for i, b in enumerate(bids):
        v_eff = b.r_score * b.v_claimed
        breach = cp.pos(b.work_tokens * cp.inv_pos(f[i]) - b.deadline_sec)
        u_i = w1 * v_eff - w2 * cp.square(f[i]) - w3 * breach
        d_i = w1 * v_eff - w2 * (f_max ** 2) - w3 * (b.work_tokens / max(b.f_min, 1e-3)) - 1.0
        utilities.append(max(v_eff, 1e-3) * cp.log(u_i - d_i))

    prob = cp.Problem(cp.Maximize(cp.sum(utilities)), constraints)
    try:
        prob.solve(solver=cp.CLARABEL)
    except Exception:
        prob.solve(solver=cp.SCS)

    if prob.status not in (cp.OPTIMAL, cp.OPTIMAL_INACCURATE) or f.value is None:
        return _equal_split(bids, f_max, f"solver_{prob.status}")

    return {
        "allocations": {bids[i].name: round(float(f.value[i]), 6) for i in range(n)},
        "fallback_used": False,
        "fallback_reason": None,
        "f_max": f_max,
    }
