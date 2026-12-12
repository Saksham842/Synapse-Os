"""
SynapseOS Department Agent History & Telemetry Persistence Layer.

Persists historical coalition execution rounds and individual worker outputs
to SQLite (dept_agents/history.db).
"""

import os
import sqlite3
from typing import List, Dict, Any, Optional
from datetime import datetime

DEFAULT_DB_PATH = os.path.join(os.path.dirname(__file__), "history.db")


def get_db_connection(db_path: str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_history_db(db_path: str = DEFAULT_DB_PATH) -> None:
    """Creates the rounds and worker_outputs tables if they do not exist."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rounds (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            round_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            department TEXT NOT NULL,
            bid_V REAL NOT NULL,
            bid_W REAL NOT NULL,
            bid_D REAL NOT NULL,
            f_i_granted REAL NOT NULL,
            mode TEXT NOT NULL,
            tokens_actual INTEGER NOT NULL,
            W_i_actual REAL NOT NULL,
            reputation_before REAL NOT NULL,
            reputation_after REAL NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS worker_outputs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            round_id TEXT NOT NULL,
            department TEXT NOT NULL,
            worker_name TEXT NOT NULL,
            output_text TEXT NOT NULL,
            tokens INTEGER NOT NULL
        )
    """)

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_rounds_id ON rounds(round_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_rounds_dept ON rounds(department)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_workers_round ON worker_outputs(round_id)")

    conn.commit()
    conn.close()


def record_round_entry(
    round_id: str,
    timestamp: str,
    department: str,
    bid_V: float,
    bid_W: float,
    bid_D: float,
    f_i_granted: float,
    mode: str,
    tokens_actual: int,
    W_i_actual: float,
    reputation_before: float,
    reputation_after: float,
    worker_outputs: List[Dict[str, Any]],
    db_path: str = DEFAULT_DB_PATH,
) -> None:
    """Inserts a single department's round telemetry and worker outputs."""
    init_history_db(db_path)
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO rounds (
            round_id, timestamp, department, bid_V, bid_W, bid_D,
            f_i_granted, mode, tokens_actual, W_i_actual,
            reputation_before, reputation_after
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        round_id,
        timestamp,
        department,
        float(bid_V),
        float(bid_W),
        float(bid_D),
        float(f_i_granted),
        mode,
        int(tokens_actual),
        float(W_i_actual),
        float(reputation_before),
        float(reputation_after),
    ))

    for w in worker_outputs:
        cursor.execute("""
            INSERT INTO worker_outputs (
                round_id, department, worker_name, output_text, tokens
            ) VALUES (?, ?, ?, ?, ?)
        """, (
            round_id,
            department,
            w.get("worker_name", "Unknown Worker"),
            str(w.get("output_text", "")),
            int(w.get("tokens", 0)),
        ))

    conn.commit()
    conn.close()


def get_recent_rounds(n: int = 20, db_path: str = DEFAULT_DB_PATH) -> List[Dict[str, Any]]:
    """
    Returns department telemetry rows for the latest 'n' rounds.
    If n=1, returns all department rows (e.g. 7 rows) belonging to the latest round.
    """
    init_history_db(db_path)
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    # Find the top n distinct round_ids by most recent id
    cursor.execute("""
        SELECT round_id
        FROM rounds
        GROUP BY round_id
        ORDER BY MAX(id) DESC
        LIMIT ?
    """, (n,))
    round_id_rows = cursor.fetchall()
    if not round_id_rows:
        conn.close()
        return []

    target_round_ids = [r["round_id"] for r in round_id_rows]
    placeholders = ",".join("?" for _ in target_round_ids)

    cursor.execute(f"""
        SELECT *
        FROM rounds
        WHERE round_id IN ({placeholders})
        ORDER BY id ASC
    """, target_round_ids)

    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_department_history(name: str, n: int = 20, db_path: str = DEFAULT_DB_PATH) -> List[Dict[str, Any]]:
    """Returns the latest n rows for a specific department."""
    init_history_db(db_path)
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM rounds
        WHERE department = ?
        ORDER BY id DESC
        LIMIT ?
    """, (name, n))

    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_worker_outputs(round_id: Optional[str] = None, db_path: str = DEFAULT_DB_PATH) -> List[Dict[str, Any]]:
    """Returns worker outputs, optionally filtered by round_id."""
    init_history_db(db_path)
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    if round_id:
        cursor.execute("SELECT * FROM worker_outputs WHERE round_id = ? ORDER BY id ASC", (round_id,))
    else:
        cursor.execute("SELECT * FROM worker_outputs ORDER BY id ASC")

    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]
