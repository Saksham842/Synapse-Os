"""
SynapseOS Coalition Orchestration Layer.

Collects pre-bids from all 7 department Queens, solves cooperative Nash Bargaining
allocation in ONE single global optimization problem, and executes all 7 Queen pipelines
concurrently via asyncio.gather with automated SQLite telemetry persistence.
"""

import time
import uuid
import asyncio
import logging
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

from app.models import Queen, MethodComparison
from app.allocator import solve_nash_allocation
from dept_agents.agents import ALL_QUEENS
from dept_agents.history import record_round_entry, DEFAULT_DB_PATH

logger = logging.getLogger("synapseos.coalition")


async def run_coalition_round(
    F_max: float = 48.0,
    deadline_multiplier: float = 1.0,
    db_path: str = DEFAULT_DB_PATH,
) -> Dict[str, Any]:
    """
    Executes one complete 7-department coalition round:
    1. Collect pre-bids from all 7 Queens.
    2. Solves cooperative Nash Bargaining CPU cycle allocation in ONE single solve.
    3. Concurrently executes all 7 Queens via asyncio.gather pacing under granted f_i.
    4. Persists 7 round rows and 21 worker output rows to history.db.
    5. Returns unified execution telemetry.
    """
    round_id = f"rnd_{uuid.uuid4().hex[:8]}"
    round_timestamp = datetime.now(timezone.utc).isoformat()

    # -----------------------------------------------------------------
    # STEP 1: Collect Pre-Bids across all 7 Department Queens
    # -----------------------------------------------------------------
    pre_bids: List[Dict[str, Any]] = []
    for queen in ALL_QUEENS:
        bid = queen.get_pre_bid()
        if deadline_multiplier != 1.0:
            bid["D"] = max(0.5, round(bid["D"] * deadline_multiplier, 3))
        pre_bids.append(bid)

    # -----------------------------------------------------------------
    # STEP 2: Solve Global Nash Bargaining Allocation (Kumar et al., 2023)
    # -----------------------------------------------------------------
    queen_models = [
        Queen(
            name=b["name"],
            V=float(b["V"]),
            W=float(b["W"]),
            D=float(b["D"]),
            reputation=float(b["reputation_before"]),
        )
        for b in pre_bids
    ]

    nash_solution: MethodComparison = solve_nash_allocation(
        F_max=F_max,
        queens=queen_models,
        w1=1.0,
        w2=0.01,
        w3=2.0,
    )

    # Map allocated f_i per department
    allocation_map: Dict[str, float] = {}
    for alloc in nash_solution.allocations:
        allocation_map[alloc.name] = alloc.f_i

    # -----------------------------------------------------------------
    # STEP 3: Concurrently Execute All 7 Queens via asyncio.gather
    # -----------------------------------------------------------------
    tasks = []
    for queen, bid in zip(ALL_QUEENS, pre_bids):
        f_i = allocation_map.get(queen.department_name, F_max / len(ALL_QUEENS))
        tasks.append(queen.execute(pre_bid=bid, f_i_granted=f_i))

    dept_results: List[Dict[str, Any]] = await asyncio.gather(*tasks)

    # -----------------------------------------------------------------
    # STEP 4: Persist Historical Telemetry (7 rounds, 21 worker outputs)
    # -----------------------------------------------------------------
    for bid, res in zip(pre_bids, dept_results):
        dept_name = res["department"]
        f_i = allocation_map.get(dept_name, 0.0)
        record_round_entry(
            round_id=round_id,
            timestamp=round_timestamp,
            department=dept_name,
            bid_V=bid["V"],
            bid_W=bid["W"],
            bid_D=bid["D"],
            f_i_granted=f_i,
            mode=res["mode"],
            tokens_actual=res["tokens_actual"],
            W_i_actual=res["W_i_actual"],
            reputation_before=res["reputation_before"],
            reputation_after=res["reputation_after"],
            worker_outputs=res.get("worker_outputs", []),
            db_path=db_path,
        )

    # -----------------------------------------------------------------
    # STEP 5: Compile Final Coalition Telemetry
    # -----------------------------------------------------------------
    total_tokens = sum(r["tokens_actual"] for r in dept_results)
    distinct_allocations = set(round(a.f_i, 2) for a in nash_solution.allocations)
    contention_proven = len(distinct_allocations) > 1

    allocations_serializable = [
        a.model_dump() if hasattr(a, "model_dump") else a.dict()
        for a in nash_solution.allocations
    ]

    return {
        "round_id": round_id,
        "timestamp": round_timestamp,
        "F_max": F_max,
        "solver_method": nash_solution.method,
        "total_utility": nash_solution.total_utility,
        "total_cpu_used": nash_solution.total_cpu_used,
        "contention_proven": contention_proven,
        "allocations": allocations_serializable,
        "department_results": dept_results,
        "total_tokens_used": total_tokens,
    }
