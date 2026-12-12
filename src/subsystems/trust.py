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


def filter_learnings(candidates: list[dict]) -> list[dict]:
    eligible = [c for c in candidates if float(c.get("confidence", 0.0)) >= MIN_LEARNING_CONFIDENCE]
    eligible.sort(key=lambda c: float(c.get("confidence", 0.0)), reverse=True)
    return eligible[:MAX_LEARNINGS]
