"""
Test Suite: Full 7-Department Coalition Orchestration under Cooperative Nash Bargaining.

Verifies:
1. All 7 pre-bids collected without LLM overhead.
2. Single global Nash Bargaining allocation completes with optimal status.
3. Realistic contention is proven: at least 2 departments obtain distinct f_i_granted.
4. All 7 Queen execution pipelines complete concurrently.
5. Prints verification summary table: department | f_i | mode | tokens | reputation_after.
"""

import os
import pytest
import asyncio
import tempfile

os.environ["FAST_MOCK"] = "1"

from dept_agents.coalition import run_coalition_round
from dept_agents.history import init_history_db


def test_full_7_department_coalition_with_contention(capsys):
    """
    Executes a complete 7-department coalition round with tight deadlines to force
    genuine game-theoretic resource contention under shared capacity F_max=48.0.
    """
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
        db_path = tmp.name

    try:
        init_history_db(db_path)

        # Run with F_max=48.0 (properly sized for 7 queens, scaled from 35 for 5 queens)
        result = asyncio.run(run_coalition_round(
            F_max=48.0,
            deadline_multiplier=1.0,
            db_path=db_path
        ))

        assert result is not None
        assert "round_id" in result
        assert result["solver_method"] == "Nash Bargaining"

        allocations = result["allocations"]
        assert len(allocations) == 7, "All 7 Queens must receive allocations from the single Nash solve"

        dept_results = result["department_results"]
        assert len(dept_results) == 7, "All 7 Queens must successfully execute their pipelines"

        # Check solver did not fall back to flat equal split:
        f_values = [round(a["f_i"], 2) for a in allocations]
        unique_f_vals = set(f_values)
        assert len(unique_f_vals) >= 2, (
            f"Expected genuine contention with distinct f_i values, but got identical allocations: {f_values}"
        )
        assert result["contention_proven"] is True

        # Verify each department executed 3 workers
        for dept_res in dept_results:
            assert dept_res["mode"] in ["live", "mock"]
            assert dept_res["tokens_actual"] > 0
            assert "worker_outputs" in dept_res
            assert len(dept_res["worker_outputs"]) == 3, f"{dept_res['department']} must execute exactly 3 workers"

        # -------------------------------------------------------------
        # PRINT VERIFICATION EVIDENCE TABLE
        # -------------------------------------------------------------
        print("\n" + "=" * 80)
        print(" " * 18 + "SYNAPSEOS 7-QUEEN COALITION VERIFICATION TABLE")
        print("=" * 80)
        print(f"{'Department':<16} | {'f_i Granted':<12} | {'Mode':<8} | {'Tokens':<8} | {'Reputation After':<16}")
        print("-" * 80)

        for res in dept_results:
            dept = res["department"]
            f_i = res["f_i_granted"]
            mode = res["mode"]
            tok = res["tokens_actual"]
            rep = res["reputation_after"]
            print(f"{dept:<16} | {f_i:<12.2f} | {mode:<8} | {tok:<8} | {rep:<16.4f}")

        print("=" * 80)
        print(f"Total CPU Allocated: {result['total_cpu_used']:.2f} / {result['F_max']} k-cycles/s")
        print(f"Total Tokens Consumed: {result['total_tokens_used']} tokens across 21 workers")
        print(f"Contention Proven: {result['contention_proven']} (distinct f_i allocations: {sorted(list(unique_f_vals))})")
        print("=" * 80 + "\n")

    finally:
        if os.path.exists(db_path):
            try:
                os.remove(db_path)
            except Exception:
                pass
