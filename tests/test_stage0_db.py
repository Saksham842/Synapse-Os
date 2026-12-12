"""Stage 0 SQLite schema tests: enforce CHECK (autonomy_level = 'human-assisted')."""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.db import init_db


def test_sqlite_autonomy_ceiling_enforced(tmp_path: Path) -> None:
    conn = init_db(tmp_path / "synapse_stage0.db")

    conn.execute("INSERT INTO tasks (id, playbook) VALUES ('T-1', 'receipt_scanner')")
    conn.commit()

    for bad_level in ("autonomous", "human-led", "auto"):
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                "INSERT INTO tasks (id, playbook, autonomy_level) VALUES (?, ?, ?)",
                (f"T-{bad_level}", "receipt_scanner", bad_level),
            )
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                "INSERT INTO agent_runs (task_id, playbook, model_used, autonomy_level) VALUES (?, ?, ?, ?)",
                ("T-1", "receipt_scanner", "none", bad_level),
            )
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                "INSERT INTO approval_queue (task_id, record_id, severity, defect_tags, autonomy_level) VALUES (?, ?, ?, ?, ?)",
                ("T-1", "REC-001", "HIGH", "missing_po_ref", bad_level),
            )
    conn.close()
