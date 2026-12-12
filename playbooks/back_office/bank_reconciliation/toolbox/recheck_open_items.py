"""Deterministic $0.00 re-check pass over prior unresolved exceptions when new bank rows arrive."""

from __future__ import annotations

import sys
from pathlib import Path

BANK_TOOLBOX = Path(__file__).resolve().parent
if str(BANK_TOOLBOX) not in sys.path:
    sys.path.insert(0, str(BANK_TOOLBOX))

from bank_match import _match_row


def recheck_exceptions(open_items: list[dict], new_bank_rows: list[dict]) -> dict:
    used_bank_ids: set[str] = set()
    resolved_count = 0
    updated: list[dict] = []

    for item in open_items:
        copy = dict(item)
        if not copy.get("resolved", False):
            hit = _match_row(copy, new_bank_rows, used_bank_ids)
            if hit:
                used_bank_ids.add(hit["bank_tx_id"])
                copy["resolved"] = True
                copy["matched_bank_tx_id"] = hit["bank_tx_id"]
                resolved_count += 1
        updated.append(copy)

    return {"items": updated, "resolved_count": resolved_count, "llm_cost_usd": 0.0}
