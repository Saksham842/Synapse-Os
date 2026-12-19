"""Minimal SQLite schema for Phase-A with DB-enforced human-assisted ceiling."""

from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS tasks (
    id TEXT PRIMARY KEY,
    playbook TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    autonomy_level TEXT NOT NULL DEFAULT 'human-assisted'
        CHECK (autonomy_level = 'human-assisted'),
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS agent_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id TEXT NOT NULL,
    playbook TEXT NOT NULL,
    model_used TEXT NOT NULL,
    autonomy_level TEXT NOT NULL DEFAULT 'human-assisted'
        CHECK (autonomy_level = 'human-assisted'),
    tokens_in INTEGER NOT NULL DEFAULT 0,
    tokens_out INTEGER NOT NULL DEFAULT 0,
    cost_usd REAL NOT NULL DEFAULT 0.0,
    latency_ms REAL NOT NULL DEFAULT 0.0,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS reputation (
    playbook TEXT PRIMARY KEY,
    score REAL NOT NULL DEFAULT 1.0,
    update_count INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS approval_queue (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    queen_id TEXT NOT NULL DEFAULT 'back_office',
    task_id TEXT NOT NULL,
    record_id TEXT NOT NULL,
    severity TEXT NOT NULL CHECK (severity IN ('CRITICAL', 'HIGH')),
    defect_tags TEXT NOT NULL,
    autonomy_level TEXT NOT NULL DEFAULT 'human-assisted'
        CHECK (autonomy_level = 'human-assisted'),
    decision TEXT NOT NULL DEFAULT 'pending'
        CHECK (decision IN ('pending', 'approved', 'rejected')),
    reason TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


def init_db(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA_SQL)
    cols = {r[1] for r in conn.execute("PRAGMA table_info(approval_queue)").fetchall()}
    if "queen_id" not in cols:
        conn.execute("ALTER TABLE approval_queue ADD COLUMN queen_id TEXT NOT NULL DEFAULT 'back_office'")
    conn.commit()
    return conn
