import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import pytest
from stability_test_harness import run_simulation, get_real_queens_specs


def test_ground_truth_specs_exist():
    specs = get_real_queens_specs()
    assert len(specs) == 7
    expected_queens = {"Sales", "Marketing", "Operations", "Intelligence", "Customer", "Back Office", "Deals"}
    assert set(specs.keys()) == expected_queens

    # Verify W and D for critical queens
    assert specs["Sales"]["W"] == 36.0
    assert specs["Sales"]["D"] == 1.0
    assert specs["Customer"]["W"] == 18.0
    assert specs["Customer"]["D"] == 2.4


def test_stability_harness_k3_execution():
    """Run a 15-round smoke test for nominal K=3.0."""
    result = run_simulation(F_max=55.0, K=3.0, num_rounds=15)
    assert result["num_rounds"] == 15
    assert len(result["winners"]) == 15
    assert "Sales" in result["f_trajectories"]
    assert len(result["f_trajectories"]["Sales"]) == 15
    # Verify initial round 1 reputation is 0.80
    for q in result["queen_names"]:
        assert result["r_trajectories"][q][0] == 0.80


def test_stability_harness_tight_fmax_causes_breaches():
    """Verify that F_max=55.0 triggers breaches in round 1 for all queens."""
    result = run_simulation(F_max=55.0, K=3.0, num_rounds=2)
    # In round 1, all 7 queens miss deadline under F_max=55.0
    r1_metrics = result["rounds_data"][0]["metrics"]
    for q, m in r1_metrics.items():
        assert m["shortfall"] > 0.0, f"{q} should have missed deadline in round 1 under tight capacity"
