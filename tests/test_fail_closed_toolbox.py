"""Unit tests for fail-closed toolbox/ escalation rules."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "playbooks" / "back_office" / "receipt_scanner" / "toolbox"))

from parse_normalize import normalize_receipt


def _base_rec(**overrides) -> dict:
    rec = {
        "record_id": "FC-001",
        "vendor_raw": "Shell Fleet",
        "invoice_id_raw": "INV-1001",
        "date_raw": "2026-11-05",
        "subtotal": 100.0,
        "tax": 8.0,
        "total_raw": "$108.00",
        "total": 108.0,
        "po_ref": None,
        "memo": "Routine fuel purchase",
    }
    rec.update(overrides)
    return rec


def test_fail_closed_non_ascii_vendor() -> None:
    res = normalize_receipt(_base_rec(vendor_raw="Shëll Fléet"))
    assert res["needs_llm"] is True
    assert "non_ascii_or_encoded_vendor" in res["undecidable_reason"]


def test_allowlist_auto_decide_clean_vs_unlisted_vendor() -> None:
    clean = normalize_receipt(_base_rec())
    assert clean["needs_llm"] is False

    unlisted = normalize_receipt(_base_rec(vendor_raw="Apx Lmb..."))
    assert unlisted["needs_llm"] is True
    assert "vendor_not_in_allowlist" in unlisted["undecidable_reason"]

    out_of_window = normalize_receipt(_base_rec(date_raw="2027-06-15"))
    assert out_of_window["needs_llm"] is True
    assert "date_outside_policy_window" in out_of_window["undecidable_reason"]


def test_fail_closed_non_ledger_currency() -> None:
    res = normalize_receipt(_base_rec(total_raw="CAD $108.00"))
    assert res["needs_llm"] is True
    assert "non_ledger_currency" in res["undecidable_reason"]


def test_fail_closed_multiline_field() -> None:
    res = normalize_receipt(_base_rec(invoice_id_raw="INV\n1001"))
    assert res["needs_llm"] is True
    assert "multiline_field" in res["undecidable_reason"]


def test_fail_closed_credit_or_negative_memo() -> None:
    res = normalize_receipt(_base_rec(total_raw="-$85.00", total=-85.0, memo="Store credit / refund?"))
    assert res["needs_llm"] is True
    assert "credit_or_negative" in res["undecidable_reason"]


def test_fail_closed_strict_schema_mismatch() -> None:
    res = normalize_receipt(_base_rec(total_raw="1.4e2", invoice_id_raw="BADREF"))
    assert res["needs_llm"] is True
    assert "strict_schema" in res["undecidable_reason"]
