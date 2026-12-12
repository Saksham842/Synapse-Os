"""
Test Suite: Data Layer & Persistence Verification.

Verifies:
1. Coalition round writes exactly 7 department rows to 'rounds' table.
2. Coalition round writes exactly 21 worker outputs (3 per department) to 'worker_outputs' table.
3. get_recent_rounds(1) correctly queries the 7 department rows.
4. get_department_history(...) correctly retrieves targeted department history.
"""

import os
import pytest
import asyncio
import tempfile

os.environ["FAST_MOCK"] = "1"

from dept_agents.coalition import run_coalition_round
from dept_agents.history import (
    init_history_db,
    get_recent_rounds,
    get_department_history,
    get_worker_outputs,
)


def test_data_layer_coalition_persistence():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
        db_path = tmp.name

    try:
        init_history_db(db_path)

        # Run 1 coalition round
        result = asyncio.run(run_coalition_round(F_max=35.0, db_path=db_path))
        round_id = result["round_id"]

        # 1. Assert get_recent_rounds(1) returns exactly 7 rows
        recent_rows = get_recent_rounds(n=1, db_path=db_path)
        assert len(recent_rows) == 7, f"Expected 7 department rows for 1 coalition round, got {len(recent_rows)}"

        # Verify essential fields in rounds table
        expected_depts = {"Sales", "Marketing", "Operations", "Intelligence", "Customer", "Back Office", "Deals"}
        retrieved_depts = set(r["department"] for r in recent_rows)
        assert retrieved_depts == expected_depts, f"Mismatch in persisted departments: {retrieved_depts}"

        for row in recent_rows:
            assert row["round_id"] == round_id
            assert row["bid_V"] > 0
            assert row["bid_W"] > 0
            assert row["bid_D"] > 0
            assert row["f_i_granted"] > 0
            assert row["mode"] in ["live", "mock"]
            assert row["tokens_actual"] > 0
            assert row["reputation_after"] > 0

        # 2. Assert worker_outputs has exactly 21 rows (3 per department)
        worker_rows = get_worker_outputs(round_id=round_id, db_path=db_path)
        assert len(worker_rows) == 21, f"Expected 21 worker outputs across 7 departments, got {len(worker_rows)}"

        # Verify each department contributed exactly 3 worker outputs
        dept_worker_counts = {}
        for w in worker_rows:
            dept = w["department"]
            dept_worker_counts[dept] = dept_worker_counts.get(dept, 0) + 1
            assert len(w["output_text"]) > 0
            assert w["tokens"] > 0

        for dept in expected_depts:
            assert dept_worker_counts.get(dept) == 3, f"Department {dept} should have 3 worker outputs, got {dept_worker_counts.get(dept)}"

        # 3. Test department history query
        sales_hist = get_department_history("Sales", n=10, db_path=db_path)
        assert len(sales_hist) >= 1
        assert sales_hist[0]["department"] == "Sales"

    finally:
        if os.path.exists(db_path):
            try:
                os.remove(db_path)
            except Exception:
                pass
