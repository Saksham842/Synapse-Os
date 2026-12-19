"""Shared SQLite lifecycle, bounded reflection cap, and queue helpers for all 3 live Queens."""

from __future__ import annotations

import sqlite3
import uuid

from src.subsystems.trust import get_reputation

MAX_REFLECTION_RETRIES = 2


def start_queen_task(conn: sqlite3.Connection, prefix: str, queen_playbook: str, max_retries: int) -> str:
    if max_retries > MAX_REFLECTION_RETRIES:
        raise ValueError(f"max_retries cannot exceed {MAX_REFLECTION_RETRIES}")
    task_id = f"{prefix}-{uuid.uuid4().hex[:8]}"
    conn.execute(
        "INSERT INTO tasks (id, playbook, status, autonomy_level) VALUES (?, ?, ?, 'human-assisted')",
        (task_id, queen_playbook, "running"),
    )
    return task_id


def finalize_queen_task(
    conn: sqlite3.Connection,
    queen_id: str,
    task_id: str,
    escalated_rows: list[dict],
    playbooks: tuple[str, ...],
) -> dict[str, float]:
    for ex in escalated_rows:
        conn.execute(
            """
            INSERT INTO approval_queue (queen_id, task_id, record_id, severity, defect_tags, autonomy_level, decision)
            VALUES (?, ?, ?, ?, ?, 'human-assisted', 'pending')
            """,
            (queen_id, task_id, ex["record_id"], ex["severity"], ",".join(ex["defect_tags"])),
        )

    reps: dict[str, float] = {}
    for pb in playbooks:
        reps[pb] = get_reputation(conn, pb)
        conn.execute(
            """
            INSERT INTO agent_runs (task_id, playbook, model_used, autonomy_level, tokens_in, tokens_out, cost_usd, latency_ms)
            VALUES (?, ?, 'toolbox_deterministic', 'human-assisted', 0, 0, 0.0, 0.0)
            """,
            (task_id, pb),
        )

    conn.execute("UPDATE tasks SET status = 'awaiting_approval' WHERE id = ?", (task_id,))
    conn.commit()
    return reps
