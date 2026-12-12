"""Stage 2 TDD suite: CVXPY Allocator, Trust EMA, HMAC Nonce Cache, Stability Lab, Ablation."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.generate_synthetic_smb import generate_dataset


def test_allocator_feasible_and_infeasible_equal_split_fallback() -> None:
    from src.subsystems.allocator import WorkloadBid, solve_nash_usd_allocation

    bids = [
        WorkloadBid(name="receipt_scanner", v_claimed=120.0, work_tokens=40.0, deadline_sec=10.0, f_min=1.0, r_score=1.0),
        WorkloadBid(name="expense_reconciler", v_claimed=450.0, work_tokens=60.0, deadline_sec=8.0, f_min=1.0, r_score=0.95),
        WorkloadBid(name="bank_reconciliation", v_claimed=300.0, work_tokens=50.0, deadline_sec=12.0, f_min=1.0, r_score=0.90),
    ]
    res = solve_nash_usd_allocation(bids, f_max=25.0)
    assert res["fallback_used"] is False
    assert sum(res["allocations"].values()) <= 25.0 + 1e-4
    assert all(f >= 1.0 - 1e-4 for f in res["allocations"].values())

    # Structural oversubscription: sum(f_min) = 15.0 > f_max = 9.0 -> equal split + logged event
    infeasible_bids = [
        WorkloadBid(name="receipt_scanner", v_claimed=100.0, work_tokens=40.0, deadline_sec=10.0, f_min=5.0, r_score=1.0),
        WorkloadBid(name="expense_reconciler", v_claimed=200.0, work_tokens=60.0, deadline_sec=8.0, f_min=5.0, r_score=1.0),
        WorkloadBid(name="bank_reconciliation", v_claimed=150.0, work_tokens=50.0, deadline_sec=12.0, f_min=5.0, r_score=1.0),
    ]
    fb = solve_nash_usd_allocation(infeasible_bids, f_max=9.0)
    assert fb["fallback_used"] is True
    assert fb["fallback_reason"] == "f_min_infeasible"
    assert all(pytest.approx(3.0, abs=1e-4) == v for v in fb["allocations"].values())


def test_trust_ema_updates_and_capped_learnings(tmp_path: Path) -> None:
    from src.db import init_db
    from src.subsystems.trust import filter_learnings, get_reputation, update_approval_ema

    conn = init_db(tmp_path / "trust.db")
    assert get_reputation(conn, "expense_reconciler") == 1.0

    r1 = update_approval_ema(conn, "expense_reconciler", approved=0)
    assert pytest.approx(0.9, abs=1e-6) == r1
    r2 = update_approval_ema(conn, "expense_reconciler", approved=1)
    assert pytest.approx(0.91, abs=1e-6) == r2
    conn.close()

    candidates = [
        {"rule": f"instinct-{i}", "confidence": 0.75 + i * 0.02} for i in range(8)
    ] + [{"rule": "low-conf", "confidence": 0.50}]
    kept = filter_learnings(candidates)
    assert len(kept) == 6
    assert all(item["confidence"] >= 0.7 for item in kept)


def test_federation_hmac_stale_and_nonce_replay_rejection() -> None:
    from src.subsystems.federation import NonceCache, sign_envelope, verify_envelope

    cache = NonceCache(ttl_seconds=30.0)
    env = sign_envelope("back_office_queen", {"batch_id": "B-1", "total_usd": 420.50}, secret="test-secret")

    ok, reason = verify_envelope(env, secret="test-secret", nonce_cache=cache)
    assert ok is True and reason == "ok"

    # Replay with exact same nonce within 30s must fail
    ok_replay, reason_replay = verify_envelope(env, secret="test-secret", nonce_cache=cache)
    assert ok_replay is False and reason_replay == "replay_detected"

    # Tampered payload must fail
    tampered = dict(env)
    tampered["payload"] = {"batch_id": "B-1", "total_usd": 9999.00}
    ok_tamp, reason_tamp = verify_envelope(tampered, secret="test-secret", nonce_cache=NonceCache())
    assert ok_tamp is False and reason_tamp == "invalid_signature"

    # Stale timestamp (> 30s) must fail
    stale = sign_envelope("back_office_queen", {"batch_id": "B-2"}, secret="test-secret", timestamp=time.time() - 45.0)
    ok_stale, reason_stale = verify_envelope(stale, secret="test-secret", nonce_cache=NonceCache())
    assert ok_stale is False and reason_stale == "stale_timestamp"


def test_stability_lab_retest_runs_all_k_values(tmp_path: Path) -> None:
    from src.subsystems.stability_lab import run_stability_retest

    out = tmp_path / "stability_retest.json"
    res = run_stability_retest(output_path=out)
    assert out.exists()
    assert res["f_max"] == 55.0
    assert res["total_demand"] == 152.0
    assert set(res["results_by_k"].keys()) == {"0.5", "3.0", "8.0"}
    assert res["overall_verdict"] in ("PASS", "FAIL")


def test_ablation_reproducibility_and_compression_bypass(tmp_path: Path) -> None:
    from benchmarks.run_ablation import safe_compress_prose, run_ablation

    text = 'Invoice INV-1042 on 2026-11-05 for $1,240.50 SELECT * FROM invoices {"amount": 1240.50}'
    compressed, bypassed = safe_compress_prose(text)
    assert bypassed is True
    assert "INV-1042" in compressed and "2026-11-05" in compressed and "$1,240.50" in compressed

    generate_dataset(tmp_path, seed=42)
    r1 = run_ablation(workspace_dir=tmp_path, output_dir=tmp_path / "out1", enable_compression=False)
    r2 = run_ablation(workspace_dir=tmp_path, output_dir=tmp_path / "out2", enable_compression=False)
    assert len(r1["rungs"]) == 5
    for a, b in zip(r1["rungs"], r2["rungs"]):
        assert a["rung"] == b["rung"]
        assert a["status"] == b["status"]
        assert a["cost_usd_list_price_estimate"] == b["cost_usd_list_price_estimate"]
        assert a["tokens"] == b["tokens"]
        assert a["accuracy"] == b["accuracy"]
    assert (tmp_path / "out1" / "ablation_report.md").exists()
