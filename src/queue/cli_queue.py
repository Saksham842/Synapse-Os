"""Minimal Stage 1 Approval Queue: side-by-side view, Approve, and Reject with PLAYBOOK.md diff."""

from __future__ import annotations

import argparse
import difflib
import sqlite3
from datetime import datetime
from pathlib import Path

from src.db import init_db


def list_pending(conn: sqlite3.Connection) -> list[dict]:
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT id, task_id, record_id, severity, defect_tags, autonomy_level, decision FROM approval_queue WHERE decision = 'pending' ORDER BY id"
    ).fetchall()
    return [dict(r) for r in rows]


def approve_item(conn: sqlite3.Connection, item_id: int, reason: str = "Approved by human") -> None:
    conn.execute(
        "UPDATE approval_queue SET decision = 'approved', reason = ? WHERE id = ?",
        (reason, item_id),
    )
    conn.commit()


def reject_item(
    conn: sqlite3.Connection,
    item_id: int,
    reason: str,
    playbook_path: Path = Path("playbooks/back_office/expense_reconciler/PLAYBOOK.md"),
    diffs_dir: Path = Path("workspace/finance-ops/review/playbook_diffs"),
) -> Path:
    conn.execute(
        "UPDATE approval_queue SET decision = 'rejected', reason = ? WHERE id = ?",
        (reason, item_id),
    )
    conn.commit()

    original = playbook_path.read_text(encoding="utf-8").splitlines(keepends=True)
    proposed = list(original) + [f"\n- **Human Rejection Patch (#{item_id}):** {reason}\n"]
    diff_text = "".join(
        difflib.unified_diff(
            original,
            proposed,
            fromfile=str(playbook_path),
            tofile=f"{playbook_path} (proposed)",
        )
    )

    diffs_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    diff_path = diffs_dir / f"diff_{item_id}_{stamp}.patch"
    diff_path.write_text(diff_text, encoding="utf-8")
    return diff_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Minimal Stage 1 Approval Queue CLI")
    parser.add_argument("--db", type=Path, default=Path("workspace/finance-ops/synapse.db"))
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    app = sub.add_parser("approve")
    app.add_argument("id", type=int)
    rej = sub.add_parser("reject")
    rej.add_argument("id", type=int)
    rej.add_argument("--reason", required=True)

    args = parser.parse_args()
    conn = init_db(args.db)
    if args.cmd == "list":
        for row in list_pending(conn):
            print(f"[{row['id']}] {row['record_id']} | {row['severity']} | tags={row['defect_tags']} | {row['autonomy_level']}")
    elif args.cmd == "approve":
        approve_item(conn, args.id)
        print(f"Approved #{args.id} (no auto ledger writeback)")
    elif args.cmd == "reject":
        p = reject_item(conn, args.id, args.reason)
        print(f"Rejected #{args.id}; proposed PLAYBOOK diff saved to {p}")
    conn.close()


if __name__ == "__main__":
    main()
