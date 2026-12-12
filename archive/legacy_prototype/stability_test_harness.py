"""
SynapseOS Stability & Oscillation Test Harness.

Evaluates whether the Nash Bargaining Solution (allocator.py) paired with the
reputation feedback layer (reputation.py) converges to a stable equilibrium
or enters limit-cycle oscillations / cobweb instability under adaptive agent asks.

Usage:
    python stability_test_harness.py [--f_max 55.0] [--rounds 40]
"""

import os
import sys
import argparse
import tempfile
import sqlite3
from typing import Dict, List, Any, Tuple

# Ensure SynapseOS backend packages are resolvable
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.join(CURRENT_DIR, "synapseos-mvp", "backend")
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from dept_agents.agents import ALL_QUEENS
from app.models import Queen, MethodComparison
from app.allocator import solve_nash_allocation
import app.reputation as rep


def get_real_queens_specs() -> Dict[str, Dict[str, float]]:
    """
    Extracts the ground-truth V_base, W (workload), and D (deadline)
    for all 7 Queens from the live codebase.
    """
    specs = {}
    for queen in ALL_QUEENS:
        bid = queen.get_pre_bid()
        specs[queen.department_name] = {
            "V_base": float(bid["V"]),
            "W": float(bid["W"]),
            "D": float(bid["D"]),
        }
    return specs


def initialize_reputation_db(db_path: str, queen_names: List[str], initial_score: float = 0.80):
    """
    Initializes an isolated SQLite database with initial reputation = 0.80.
    """
    rep.DB_PATH = db_path
    conn = rep.get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reputation (
            queen_name TEXT PRIMARY KEY,
            score REAL DEFAULT 1.0,
            last_claimed REAL,
            last_actual REAL,
            update_count INTEGER DEFAULT 0,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("DELETE FROM reputation")
    for name in queen_names:
        cursor.execute(
            "INSERT INTO reputation (queen_name, score, update_count) VALUES (?, ?, 0)",
            (name, initial_score)
        )
    conn.commit()
    conn.close()


def run_simulation(
    F_max: float = 55.0,
    K: float = 3.0,
    num_rounds: int = 40,
    db_path: str = None
) -> Dict[str, Any]:
    """
    Executes a single simulation run of num_rounds under gain K and capacity F_max.
    """
    queens_specs = get_real_queens_specs()
    queen_names = list(queens_specs.keys())

    if db_path is None:
        temp_file = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        db_path = temp_file.name
        temp_file.close()

    initialize_reputation_db(db_path, queen_names, initial_score=0.80)

    prev_shortfall = {name: 0.0 for name in queen_names}

    rounds_data = []
    winners = []
    f_trajectories = {name: [] for name in queen_names}
    r_trajectories = {name: [] for name in queen_names}
    v_claimed_trajectories = {name: [] for name in queen_names}
    shortfall_trajectories = {name: [] for name in queen_names}
    fallback_rounds = []

    for t in range(1, num_rounds + 1):
        # 1. Compute claimed V_i(t)
        claimed_V = {}
        for name in queen_names:
            if t == 1:
                claimed_V[name] = queens_specs[name]["V_base"]
            else:
                sf_prev = prev_shortfall[name]
                claimed_V[name] = queens_specs[name]["V_base"] * (1.0 + K * sf_prev)
            v_claimed_trajectories[name].append(claimed_V[name])

        # 2. Get current effective reputation R_i(t)
        current_R = {name: rep.get_reputation(name) for name in queen_names}
        for name in queen_names:
            r_trajectories[name].append(current_R[name])

        # 3. Call REAL solve_nash_allocation
        queen_models = [
            Queen(
                name=name,
                V=claimed_V[name],
                W=queens_specs[name]["W"],
                D=queens_specs[name]["D"],
                reputation=current_R[name]
            )
            for name in queen_names
        ]

        solution: MethodComparison = solve_nash_allocation(
            F_max=F_max,
            queens=queen_models,
            w1=1.0,
            w2=0.01,
            w3=2.0
        )

        alloc_map = {alloc.name: alloc.f_i for alloc in solution.allocations}

        # Check if fallback equal split occurred (all f_i identical to F_max/n)
        expected_equal = round(F_max / len(queen_names), 3)
        if all(abs(alloc_map[name] - expected_equal) < 1e-4 for name in queen_names):
            # Check if this was a solver fallback
            fallback_rounds.append(t)

        # Track round winner (highest allocated f_i)
        max_f = -1.0
        winner_name = None
        for name, fi in alloc_map.items():
            f_trajectories[name].append(fi)
            if fi > max_f:
                max_f = fi
                winner_name = name
        winners.append((winner_name, max_f))

        # 4. Delivery & 5. Accuracy & 6. Reputation update
        round_metrics = {}
        for name in queen_names:
            fi = alloc_map[name]
            W_i = queens_specs[name]["W"]
            D_i = queens_specs[name]["D"]
            T_i = W_i / max(fi, 1e-4)
            shortfall = max(0.0, (T_i - D_i) / D_i)
            prev_shortfall[name] = shortfall
            shortfall_trajectories[name].append(shortfall)

            if T_i > D_i:
                actual_V = claimed_V[name] / (1.0 + shortfall)
            else:
                actual_V = claimed_V[name]

            # Accuracy as min/max ratio
            c_val = max(0.001, claimed_V[name])
            a_val = max(0.001, actual_V)
            accuracy = min(c_val, a_val) / max(c_val, a_val)

            # Call REAL reputation update function
            new_r = rep.update_reputation(name, claimed_V[name], actual_V)

            round_metrics[name] = {
                "f_i": fi,
                "T_i": round(T_i, 3),
                "D_i": D_i,
                "shortfall": round(shortfall, 4),
                "claimed_V": round(claimed_V[name], 3),
                "actual_V": round(actual_V, 3),
                "accuracy": round(accuracy, 4),
                "rep_before": current_R[name],
                "rep_after": new_r
            }

        rounds_data.append({
            "round": t,
            "winner": winner_name,
            "max_f": max_f,
            "metrics": round_metrics
        })

    # Winner switches count
    winner_switches = sum(
        1 for i in range(1, len(winners)) if winners[i][0] != winners[i - 1][0]
    )

    # Last 10 rounds analysis (rounds 31 to 40)
    last_10_stats = {}
    all_settled_tight = True
    max_last10_range = 0.0

    for name in queen_names:
        last_10_f = f_trajectories[name][-10:]
        f_min = min(last_10_f)
        f_max = max(last_10_f)
        f_range = f_max - f_min
        f_mean = sum(last_10_f) / len(last_10_f)
        is_tight = f_range < 0.01

        if not is_tight:
            all_settled_tight = False

        if f_range > max_last10_range:
            max_last10_range = f_range

        last_10_stats[name] = {
            "min_f": round(f_min, 4),
            "max_f": round(f_max, 4),
            "range": round(f_range, 4),
            "mean": round(f_mean, 4),
            "is_tight": is_tight,
            "final_f": round(last_10_f[-1], 4),
            "final_rep": round(r_trajectories[name][-1], 4)
        }

    # Find convergence round X (earliest round where subsequent variation < 0.01)
    converged_round_x = None
    for r_cand in range(1, num_rounds - 4):
        # Check if from r_cand to end, every queen has max-min < 0.01
        window_ok = True
        for name in queen_names:
            sub = f_trajectories[name][r_cand - 1:]
            if (max(sub) - min(sub)) >= 0.01:
                window_ok = False
                break
        if window_ok:
            converged_round_x = r_cand
            break

    # Determine Verdict
    # Check if instability is growing (divergence)
    is_diverging = False
    if num_rounds >= 30:
        for name in queen_names:
            mid_10 = f_trajectories[name][15:25]
            late_10 = f_trajectories[name][-10:]
            if len(mid_10) > 0 and len(late_10) > 0:
                if (max(late_10) - min(late_10)) > 2.0 * (max(mid_10) - min(mid_10)) and (max(late_10) - min(late_10)) > 0.5:
                    is_diverging = True
                    break

    if all_settled_tight and converged_round_x is not None:
        verdict = f"CONVERGED — allocation stabilized by round {converged_round_x}"
    elif is_diverging:
        verdict = "DIVERGING — growing instability detected"
    else:
        verdict = "OSCILLATING — allocation has not settled after 40 rounds"

    return {
        "F_max": F_max,
        "K": K,
        "num_rounds": num_rounds,
        "queen_names": queen_names,
        "queens_specs": queens_specs,
        "rounds_data": rounds_data,
        "winners": winners,
        "winner_switches": winner_switches,
        "f_trajectories": f_trajectories,
        "r_trajectories": r_trajectories,
        "v_claimed_trajectories": v_claimed_trajectories,
        "shortfall_trajectories": shortfall_trajectories,
        "last_10_stats": last_10_stats,
        "all_settled_tight": all_settled_tight,
        "max_last10_range": round(max_last10_range, 4),
        "converged_round_x": converged_round_x,
        "verdict": verdict,
        "fallback_rounds": fallback_rounds
    }


def print_simulation_report(result: Dict[str, Any]):
    """
    Prints complete raw numbers, trajectories, winner logs, and verdicts.
    """
    F_max = result["F_max"]
    K = result["K"]
    queens = result["queen_names"]
    num_rounds = result["num_rounds"]

    print("=" * 105)
    print(f"STABILITY & OSCILLATION EXPERIMENT: F_max = {F_max}, Overreaction Gain K = {K}")
    print("=" * 105)
    print("\n[GROUND TRUTH SPECIFICATIONS]")
    print(f"{'Queen Name':<16} | {'V_base':<8} | {'Workload W':<12} | {'Deadline D':<12} | {'Req f (W/D)':<12}")
    print("-" * 75)
    for q, spec in result["queens_specs"].items():
        req_f = round(spec["W"] / spec["D"], 2)
        print(f"{q:<16} | {spec['V_base']:<8.1f} | {spec['W']:<12.1f} | {spec['D']:<12.2f} | {req_f:<12.2f}")
    f_eq = round(F_max / len(queens), 3)
    print(f"\nFair/Equal Allocation Capacity per Queen = F_max / 7 = {f_eq:.3f}")
    missed_at_equal = [q for q, s in result["queens_specs"].items() if (s["W"] / f_eq) > s["D"]]
    print(f"Queens unable to hit deadline at equal allocation ({len(missed_at_equal)}/7): {', '.join(missed_at_equal)}")

    print("\n" + "=" * 105)
    print("RAW ALLOCATION TRAJECTORY (f_i) PER ROUND (Rounds 1 - 40)")
    print("=" * 105)
    header = f"{'Rnd':<4} | {'Winner':<14} | " + " | ".join([f"{q[:7]:<7}" for q in queens])
    print(header)
    print("-" * len(header))
    for t in range(num_rounds):
        row = f"{t+1:<4} | {result['winners'][t][0]:<14} | "
        row += " | ".join([f"{result['f_trajectories'][q][t]:<7.3f}" for q in queens])
        print(row)

    print("\n" + "=" * 105)
    print("RAW REPUTATION TRAJECTORY (R_i) PER ROUND (Rounds 1 - 40)")
    print("=" * 105)
    print(header)
    print("-" * len(header))
    for t in range(num_rounds):
        row = f"{t+1:<4} | {result['winners'][t][0]:<14} | "
        row += " | ".join([f"{result['r_trajectories'][q][t]:<7.4f}" for q in queens])
        print(row)

    print("\n" + "=" * 105)
    print("LAST 10 ROUNDS STABILITY ANALYSIS (Rounds 31 - 40)")
    print("=" * 105)
    print(f"{'Queen Name':<16} | {'Min f_i':<8} | {'Max f_i':<8} | {'Range':<8} | {'Mean f_i':<9} | {'Final Rep':<10} | {'Band < 0.01?':<12}")
    print("-" * 88)
    for q in queens:
        st = result["last_10_stats"][q]
        tight_str = "YES (Settled)" if st["is_tight"] else f"NO (Delta={st['range']:.4f})"
        print(f"{q:<16} | {st['min_f']:<8.4f} | {st['max_f']:<8.4f} | {st['range']:<8.4f} | {st['mean']:<9.4f} | {st['final_rep']:<10.4f} | {tight_str:<12}")

    print("-" * 88)
    print(f"Total Winner Switches between rounds: {result['winner_switches']} times")
    print(f"Max Last-10 Rounds Range Across All Queens: {result['max_last10_range']:.4f}")
    print(f"\n>>> VERDICT: {result['verdict']}\n")


def run_full_suite(F_max: float = 55.0):
    """
    Runs the full battery of tests: K=0.5, K=3.0, and K=8.0, and prints side-by-side comparison.
    """
    gains = [0.5, 3.0, 8.0]
    results = {}

    for k in gains:
        res = run_simulation(F_max=F_max, K=k, num_rounds=40)
        results[k] = res
        print_simulation_report(res)

    print("=" * 105)
    print("SUMMARY COMPARISON ACROSS GAIN VALUES (K = 0.5 vs 3.0 vs 8.0)")
    print("=" * 105)
    print(f"{'Metric':<35} | {'K = 0.5 (Mild)':<20} | {'K = 3.0 (Nominal)':<20} | {'K = 8.0 (Aggressive)':<22}")
    print("-" * 105)
    print(f"{'Winner Switches (Count)':<35} | {results[0.5]['winner_switches']:<20} | {results[3.0]['winner_switches']:<20} | {results[8.0]['winner_switches']:<22}")
    print(f"{'Max Last-10 f_i Range':<35} | {results[0.5]['max_last10_range']:<20.4f} | {results[3.0]['max_last10_range']:<20.4f} | {results[8.0]['max_last10_range']:<22.4f}")
    print(f"{'All Queens Range < 0.01?':<35} | {str(results[0.5]['all_settled_tight']):<20} | {str(results[3.0]['all_settled_tight']):<20} | {str(results[8.0]['all_settled_tight']):<22}")
    print(f"{'Stabilized Round X':<35} | {str(results[0.5]['converged_round_x']):<20} | {str(results[3.0]['converged_round_x']):<20} | {str(results[8.0]['converged_round_x']):<22}")
    print("-" * 105)
    print(f"{'FINAL VERDICT':<35} | {results[0.5]['verdict'].split(' — ')[0]:<20} | {results[3.0]['verdict'].split(' — ')[0]:<20} | {results[8.0]['verdict'].split(' — ')[0]:<22}")
    print(f"{'Full Verdict Text':<35} | {results[0.5]['verdict']}")
    print(f"{'':<35} | {results[3.0]['verdict']}")
    print(f"{'':<35} | {results[8.0]['verdict']}")
    print("=" * 105)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SynapseOS Stability / Oscillation Test Harness")
    parser.add_argument("--f_max", type=float, default=55.0, help="Total CPU resource pool F_max")
    parser.add_argument("--k", type=float, default=None, help="Specific gain K to run (or runs full suite if omitted)")
    args = parser.parse_args()

    if args.k is not None:
        res = run_simulation(F_max=args.f_max, K=args.k, num_rounds=40)
        print_simulation_report(res)
    else:
        run_full_suite(F_max=args.f_max)
