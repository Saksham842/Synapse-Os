"""Shared workspace paths and toolbox path registration for Phase-A."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_WORKSPACE = ROOT / "workspace" / "finance-ops"
DEFAULT_DB = DEFAULT_WORKSPACE / "synapse.db"
TOOLBOX_DIRS = (
    ROOT,
    ROOT / "playbooks" / "back_office" / "receipt_scanner" / "toolbox",
    ROOT / "playbooks" / "back_office" / "expense_reconciler" / "toolbox",
    ROOT / "playbooks" / "back_office" / "bank_reconciliation" / "toolbox",
)


def ensure_toolbox_paths() -> None:
    for p in TOOLBOX_DIRS:
        s = str(p)
        if s not in sys.path:
            sys.path.insert(0, s)
