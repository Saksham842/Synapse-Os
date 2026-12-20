"""Phase-B Hardening Tests: Signed 0-Login Approval Webhook & Replay Protection."""

from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient

from src.api import server
from src.db import init_db
from src.subsystems.federation import NonceCache, sign_envelope


def _seed_pending_item(db_path: Path, record_id: str = "REC-WH-1") -> int:
    conn = init_db(db_path)
    cur = conn.execute(
        """
        INSERT INTO approval_queue (task_id, record_id, severity, defect_tags, autonomy_level, decision)
        VALUES ('TASK-WH', ?, 'HIGH', 'missing_po_ref', 'human-assisted', 'pending')
        """,
        (record_id,),
    )
    conn.commit()
    item_id = int(cur.lastrowid)
    conn.close()
    return item_id


def test_webhook_valid_approve_and_replay_rejected(monkeypatch, tmp_path: Path) -> None:
    db_path = tmp_path / "wh.db"
    ws_dir = tmp_path / "ws"
    (ws_dir / "review" / "playbook_diffs").mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(server, "DEFAULT_DB", db_path)
    monkeypatch.setattr(server, "DEFAULT_WORKSPACE", ws_dir)
    monkeypatch.setattr(server, "_WEBHOOK_NONCE_CACHE", NonceCache(ttl_seconds=30.0))
    monkeypatch.setenv("FEDERATION_SECRET", "test-webhook-secret")

    item_id = _seed_pending_item(db_path, "REC-WH-APPROVE")
    env = sign_envelope(
        sender="slack_bot",
        payload={"item_id": item_id, "action": "approve", "reason": "Verified via Slack"},
        secret="test-webhook-secret",
    )

    client = TestClient(server.app)
    res = client.post("/api/webhooks/approval-action", json=env)
    assert res.status_code == 200
    assert res.json()["status"] == "approved"
    assert res.json()["ledger_auto_writeback"] is False

    # Replay with identical signed envelope within 30s must fail with 409
    replay = client.post("/api/webhooks/approval-action", json=env)
    assert replay.status_code == 409


def test_webhook_valid_reject_writes_diff_never_auto_applies(monkeypatch, tmp_path: Path) -> None:
    db_path = tmp_path / "wh_rej.db"
    ws_dir = tmp_path / "ws"
    monkeypatch.setattr(server, "DEFAULT_DB", db_path)
    monkeypatch.setattr(server, "DEFAULT_WORKSPACE", ws_dir)
    monkeypatch.setattr(server, "_WEBHOOK_NONCE_CACHE", NonceCache(ttl_seconds=30.0))
    monkeypatch.setenv("FEDERATION_SECRET", "test-webhook-secret")

    item_id = _seed_pending_item(db_path, "REC-WH-REJECT")
    env = sign_envelope(
        sender="slack_block_kit",
        payload={
            "actions": [{"action_id": "reject", "value": str(item_id)}],
            "reason": "Require PO before matching",
        },
        secret="test-webhook-secret",
    )

    client = TestClient(server.app)
    res = client.post("/api/webhooks/approval-action", json=env)
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "rejected"
    assert body["auto_applied"] is False
    diff_file = Path(body["diff_path"])
    assert diff_file.exists()
    assert str(ws_dir / "review" / "playbook_diffs") in str(diff_file)


def test_webhook_rejects_invalid_signature_and_stale_timestamp(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(server, "_WEBHOOK_NONCE_CACHE", NonceCache(ttl_seconds=30.0))
    monkeypatch.setenv("FEDERATION_SECRET", "test-webhook-secret")
    client = TestClient(server.app)

    bad_sig = sign_envelope("slack_bot", {"item_id": 1, "action": "approve"}, secret="wrong-secret")
    res1 = client.post("/api/webhooks/approval-action", json=bad_sig)
    assert res1.status_code == 401

    stale = sign_envelope(
        "slack_bot",
        {"item_id": 1, "action": "approve"},
        secret="test-webhook-secret",
        timestamp=time.time() - 60.0,
    )
    res2 = client.post("/api/webhooks/approval-action", json=stale)
    assert res2.status_code == 401

    unsigned = {"item_id": 1, "action": "approve"}
    res3 = client.post("/api/webhooks/approval-action", json=unsigned)
    assert res3.status_code == 401


def test_federation_rejects_placeholder_secret(monkeypatch) -> None:
    import pytest
    from src.subsystems.federation import sign_envelope, verify_envelope

    with pytest.raises(ValueError, match="change-me-in-production"):
        sign_envelope("sales_ops", {"x": 1}, secret="change-me-in-production")

    monkeypatch.setenv("FEDERATION_SECRET", " Change-Me-In-Production ")
    with pytest.raises(ValueError, match="change-me-in-production"):
        verify_envelope({"sender": "a", "timestamp": time.time(), "nonce": "n1", "payload": {}, "signature": "00"})
