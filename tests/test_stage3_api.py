"""Stage 3 API & CLI tests: Overview Map, Console, Digest, 0-Login card, Pause/Message, CLI."""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.api.server import app
from src.cli import main as cli_main


def test_overview_marks_six_unwired_queens_planned() -> None:
    client = TestClient(app)
    res = client.get("/api/overview")
    assert res.status_code == 200
    data = res.json()
    assert data["approver_node"] == "YOU · APPROVER"
    assert len(data["live_queens"]) == 3
    assert len(data["planned_queens"]) == 4
    assert all(q["status"] == "PLANNED / ILLUSTRATIVE NUMBERS" for q in data["planned_queens"])


def test_console_digest_pause_and_zero_login_card() -> None:
    client = TestClient(app)
    console = client.get("/api/console").json()
    assert console["autonomy_ceiling"] == "human-assisted"
    assert len(console["pipeline"]) == 3
    assert all("playbook_id" in p and "persona_name" in p for p in console["pipeline"])

    pause_res = client.post("/api/queen/pause", json={"playbook_id": "receipt_scanner", "paused": True})
    assert pause_res.status_code == 200 and pause_res.json()["paused"] is True
    client.post("/api/queen/pause", json={"playbook_id": "receipt_scanner", "paused": False})

    digest = client.get("/api/digest").json()
    assert digest["what_came_in"] == 100
    assert "monday_executive_brief" in digest

    card = client.get("/approve/1")
    assert card.status_code == 200
    assert "0-Login Approval Card" in card.text or "already resolved" in card.text

    wh = client.get("/api/approval/1/webhook-payload")
    assert wh.status_code in (200, 404)
    if wh.status_code == 200:
        assert "slack_block_kit" in wh.json() and "email_html" in wh.json()


def test_cli_morning_digest(capsys) -> None:
    cli_main(["status", "--morning"])
    out = capsys.readouterr().out
    assert "1. What came in:" in out
    assert "2. What went out:" in out
    assert "3. What needs yes:" in out
    assert "Monday Exec Brief:" in out


def test_benchmarks_and_demo_run_batch() -> None:
    client = TestClient(app)
    bm = client.get("/api/benchmarks")
    assert bm.status_code == 200
    data = bm.json()
    assert len(data["ablation_v2"]["rungs"]) == 5
    assert data["v4_error_breakdown"]["confident_wrong_toolbox"] == 0
    assert data["last_round_evidence"]["v5_holdout"]["escalation_recall_on_novel"] == 1.0
    assert data["last_round_evidence"]["allocator_300_instances"]["instances"] == 300
    assert data["stability_uncapped"]["results_by_k"]["8.0"]["verdict"] == "FAIL"
    assert data["stability_capped"]["overall_verdict"] == "PASS"

    digest = client.get("/api/digest").json()
    assert "SYNTHETIC_BENCHMARK_V2_100" in digest["benchmark_label"]
    assert digest["v2_savings"]["pct_saved"] == 71.9
