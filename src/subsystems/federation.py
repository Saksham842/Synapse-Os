"""Federation Security: HMAC-SHA256 envelope with 30s freshness window and 30s TTL nonce cache."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import time
import uuid
from typing import Any

STALE_WINDOW_SEC = 30.0


class NonceCache:
    def __init__(self, ttl_seconds: float = STALE_WINDOW_SEC) -> None:
        self.ttl_seconds = ttl_seconds
        self._seen: dict[str, float] = {}

    def _evict_expired(self, now: float) -> None:
        expired = [k for k, exp in self._seen.items() if exp <= now]
        for k in expired:
            del self._seen[k]

    def check_and_store(self, nonce: str, now: float | None = None) -> bool:
        ts = time.time() if now is None else now
        self._evict_expired(ts)
        if nonce in self._seen:
            return False
        self._seen[nonce] = ts + self.ttl_seconds
        return True


def _canonical_bytes(sender: str, timestamp: float, nonce: str, payload: dict[str, Any]) -> bytes:
    canonical = {
        "sender": sender,
        "timestamp": round(float(timestamp), 3),
        "nonce": nonce,
        "payload": payload,
    }
    return json.dumps(canonical, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _resolve_secret(secret: str | None) -> bytes:
    val = (secret if secret is not None else os.getenv("FEDERATION_SECRET", "")).strip()
    if not val or val.lower() == "change-me-in-production":
        raise ValueError("FEDERATION_SECRET must be a non-placeholder secret (cannot be empty or 'change-me-in-production')")
    return val.encode("utf-8")


def sign_envelope(
    sender: str,
    payload: dict[str, Any],
    secret: str | None = None,
    timestamp: float | None = None,
    nonce: str | None = None,
) -> dict[str, Any]:
    key = _resolve_secret(secret)
    ts = round(time.time() if timestamp is None else float(timestamp), 3)
    msg_nonce = nonce or uuid.uuid4().hex
    sig = hmac.new(key, _canonical_bytes(sender, ts, msg_nonce, payload), hashlib.sha256).hexdigest()
    return {
        "sender": sender,
        "timestamp": ts,
        "nonce": msg_nonce,
        "payload": payload,
        "signature": sig,
    }


def verify_envelope(
    envelope: dict[str, Any],
    secret: str | None = None,
    nonce_cache: NonceCache | None = None,
    now: float | None = None,
) -> tuple[bool, str]:
    ts_now = time.time() if now is None else float(now)
    ts_msg = float(envelope.get("timestamp", 0.0))
    if abs(ts_now - ts_msg) > STALE_WINDOW_SEC:
        return False, "stale_timestamp"

    key = _resolve_secret(secret)
    expected = hmac.new(
        key,
        _canonical_bytes(envelope["sender"], ts_msg, envelope["nonce"], envelope["payload"]),
        hashlib.sha256,
    ).hexdigest()
    if not hmac.compare_digest(expected, str(envelope.get("signature", ""))):
        return False, "invalid_signature"

    if nonce_cache is not None and not nonce_cache.check_and_store(envelope["nonce"], now=ts_now):
        return False, "replay_detected"

    return True, "ok"
