"""Phase-A Trust Layer: Approval-Rate EMA, multi-Queen accuracy EMA, and capped learnings."""

from __future__ import annotations

import sqlite3

EMA_ALPHA = 0.9
MAX_LEARNINGS = 6
MIN_LEARNING_CONFIDENCE = 0.7


def get_reputation(conn: sqlite3.Connection, playbook: str) -> float:
    row = conn.execute("SELECT score FROM reputation WHERE playbook = ?", (playbook,)).fetchone()
    return float(row[0]) if row else 1.0


def update_approval_ema(conn: sqlite3.Connection, playbook: str, approved: int) -> float:
    if approved not in (0, 1):
        raise ValueError("approved must be 0 or 1")
    current = get_reputation(conn, playbook)
    updated = round(EMA_ALPHA * current + (1.0 - EMA_ALPHA) * float(approved), 6)
    conn.execute(
        """
        INSERT INTO reputation (playbook, score, update_count, updated_at)
        VALUES (?, ?, 1, datetime('now'))
        ON CONFLICT(playbook) DO UPDATE SET
            score = excluded.score,
            update_count = reputation.update_count + 1,
            updated_at = datetime('now')
        """,
        (playbook, updated),
    )
    conn.commit()
    return updated


def update_multi_queen_accuracy_ema(r_prev: float, claimed: float, actual: float, alpha: float = EMA_ALPHA) -> float:
    hi = max(claimed, actual, 1e-9)
    lo = min(claimed, actual)
    accuracy = lo / hi
    return round(alpha * r_prev + (1.0 - alpha) * accuracy, 6)


def get_bid_honesty(conn: sqlite3.Connection, queen_id: str) -> float:
    return get_reputation(conn, f"honesty:{queen_id}")


def update_bid_honesty_ema(
    conn: sqlite3.Connection,
    queen_id: str,
    v_claimed: float,
    v_actual: float,
    alpha: float = EMA_ALPHA,
) -> float:
    key = f"honesty:{queen_id}"
    current = get_reputation(conn, key)
    ratio = min(1.0, max(0.0, float(v_actual)) / max(float(v_claimed), 1e-6))
    updated = round(alpha * current + (1.0 - alpha) * ratio, 6)
    conn.execute(
        """
        INSERT INTO reputation (playbook, score, update_count, updated_at)
        VALUES (?, ?, 1, datetime('now'))
        ON CONFLICT(playbook) DO UPDATE SET
            score = excluded.score,
            update_count = reputation.update_count + 1,
            updated_at = datetime('now')
        """,
        (key, updated),
    )
    conn.commit()
    return updated


def effective_bid_value(r_approve: float, r_honesty: float, v_claimed: float) -> float:
    return round(float(r_approve) * float(r_honesty) * float(v_claimed), 6)


def filter_learnings(candidates: list[dict]) -> list[dict]:
    eligible = [c for c in candidates if float(c.get("confidence", 0.0)) >= MIN_LEARNING_CONFIDENCE]
    eligible.sort(key=lambda c: float(c.get("confidence", 0.0)), reverse=True)
    return eligible[:MAX_LEARNINGS]
