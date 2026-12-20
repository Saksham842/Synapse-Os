"""Phase-C Multi-Queen Tests: Bid-Honesty EMA, Cross-Queen HMAC Replay Rejection, 3-Queen Allocator Fallback."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.generate_marketing_fixtures import generate_marketing_fixtures
from scripts.generate_sales_fixtures import generate_sales_fixtures
from scripts.generate_synthetic_smb import generate_dataset
from src.db import init_db
from src.subsystems.allocator import WorkloadBid, solve_nash_usd_allocation
from src.subsystems.federation import NonceCache
from src.subsystems.multi_queen_coordinator import (
    run_multi_queen_cycle,
    sign_cross_queen_handoff,
    verify_cross_queen_handoff,
)
from src.subsystems.trust import effective_bid_value, get_bid_honesty, update_bid_honesty_ema


def test_bid_honesty_ema_penalizes_inflated_claim(tmp_path: Path) -> None:
    conn = init_db(tmp_path / "trust.db")
    assert get_bid_honesty(conn, "sales_ops") == 1.0

    # Queen claims 100.0 but realizes only 20.0 -> ratio = 0.2 -> R_honesty = 0.9*1.0 + 0.1*0.2 = 0.92
    r1 = update_bid_honesty_ema(conn, "sales_ops", v_claimed=100.0, v_actual=20.0)
    assert r1 == 0.92
    assert effective_bid_value(1.0, r1, 100.0) == 92.0
    conn.close()


def test_cross_queen_handoff_hmac_and_replay_rejected() -> None:
    cache = NonceCache(ttl_seconds=30.0)
    env = sign_cross_queen_handoff(
        "sales_ops",
        "marketing_ops",
        {"qualified_count": 48},
        secret="handoff-secret",
    )
    ok1, reason1 = verify_cross_queen_handoff(env, secret="handoff-secret", nonce_cache=cache)
    assert ok1 is True and reason1 == "ok"

    ok2, reason2 = verify_cross_queen_handoff(env, secret="handoff-secret", nonce_cache=cache)
    assert ok2 is False and reason2 == "replay_detected"


def test_three_queen_feasibility_fallback_and_coordinator(tmp_path: Path) -> None:
    bids = [
        WorkloadBid("back_office", 100.0, 280.0, 12.0, f_min=10.0),
        WorkloadBid("sales_ops", 60.0, 180.0, 10.0, f_min=10.0),
        WorkloadBid("marketing_ops", 60.0, 160.0, 10.0, f_min=10.0),
    ]
    infeasible = solve_nash_usd_allocation(bids, f_max=20.0)
    assert infeasible["fallback_used"] is True
    assert infeasible["fallback_reason"] == "f_min_infeasible"

    bo_ws = tmp_path / "bo"
    for sub in ("inputs", "parsed", "reconciled", "exceptions", "review"):
        (bo_ws / sub).mkdir(parents=True, exist_ok=True)
    generate_dataset(output_dir=bo_ws, seed=42)

    so_ws = tmp_path / "so"
    for sub in ("inputs", "qualified", "proposals", "crm_flags", "review/playbook_diffs"):
        (so_ws / sub).mkdir(parents=True, exist_ok=True)
    generate_sales_fixtures(seed=42, output_dir=so_ws / "inputs")

    mk_ws = tmp_path / "mk"
    for sub in ("inputs", "audits", "briefs", "attribution", "review/playbook_diffs"):
        (mk_ws / sub).mkdir(parents=True, exist_ok=True)
    generate_marketing_fixtures(seed=42, output_dir=mk_ws / "inputs")

    res = run_multi_queen_cycle(
        f_max=55.0,
        db_path=tmp_path / "multi.db",
        back_office_ws=bo_ws,
        sales_ws=so_ws,
        marketing_ws=mk_ws,
        nonce_cache=NonceCache(ttl_seconds=30.0),
    )
    assert res["handoff_verified"] is True
    assert set(res["allocator"]["allocations"].keys()) == {"back_office", "sales_ops", "marketing_ops"}
    assert sum(res["allocator"]["allocations"].values()) <= 55.01


def test_bid_honesty_experiment_penalizes_2x_inflator_share() -> None:
    from benchmarks.run_trust_experiment import run_trust_experiment

    res = run_trust_experiment(rounds=40, f_max=55.0, seed=42)
    r40 = res["round_40_summary"]
    share_off = r40["honesty_off"]["allocations"]["queen_a_inflator"]
    share_on = r40["honesty_on"]["allocations"]["queen_a_inflator"]
    assert share_on < share_off
    assert r40["inflator_share_delta_on_minus_off"] < 0
    assert r40["honesty_on"]["r_honesty"]["queen_a_inflator"] < 0.60
