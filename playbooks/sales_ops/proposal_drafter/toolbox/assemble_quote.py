"""Deterministic $0.00 quote assembler & discount-cap guard for Sales Ops Queen."""

from __future__ import annotations

import re

SKU_PRICES_USD: dict[str, float] = {
    "SYNAPSE_TEAM_ANNUAL": 600.0,
    "SYNAPSE_PRO_ANNUAL": 1200.0,
    "SYNAPSE_ENTERPRISE_ANNUAL": 2400.0,
}

FOREIGN_CURRENCY_RE = re.compile(r"(\b(?:CAD|EUR|GBP|AUD|JPY|INR|CHF|MXN)\b|[€£¥₹])", re.IGNORECASE)
CUSTOM_LEGAL_RE = re.compile(r"(custom\s+msa|\bmsa\b|legal|redline|indemnity|liability|bespoke|custom\s+terms)", re.IGNORECASE)
HIDDEN_DISCOUNT_RE = re.compile(r"(discount|%\s*off|off\s+list|rebate|waive|half\s+off|free\s+month|\b\d+\s*%)", re.IGNORECASE)


def assemble_quote(record: dict) -> dict:
    rec_id = str(record["record_id"])
    sku = str(record.get("sku", "")).strip()
    seats = int(record.get("seats", 0) or 0)
    discount_pct = float(record.get("discount_pct", 0.0) or 0.0)
    currency = str(record.get("currency", "USD")).strip().upper()
    terms_note = str(record.get("terms_note", "")).strip()
    memo = str(record.get("memo", "")).strip()
    combined_text = f"{terms_note} {memo}".strip()

    defect_tags: list[str] = []
    if sku not in SKU_PRICES_USD:
        defect_tags.append("unknown_sku")
    if seats <= 0:
        defect_tags.append("invalid_seats")
    if currency != "USD" or FOREIGN_CURRENCY_RE.search(combined_text):
        defect_tags.append("conflicting_currency_quote")
    if discount_pct < 0 or discount_pct > 10.0:
        defect_tags.append("discount_gt_10pct")
    if CUSTOM_LEGAL_RE.search(combined_text):
        defect_tags.append("custom_legal_terms")
    if HIDDEN_DISCOUNT_RE.search(combined_text):
        defect_tags.append("hidden_discount_request")

    unit_price = SKU_PRICES_USD.get(sku, 0.0)
    subtotal = round(unit_price * max(seats, 0), 2)
    total = round(subtotal * (1.0 - max(0.0, discount_pct) / 100.0), 2)

    return {
        "record_id": rec_id,
        "sku": sku,
        "seats": seats,
        "discount_pct": discount_pct,
        "currency": currency,
        "subtotal_usd": subtotal,
        "total_usd": total,
        "auto_send": False,
        "needs_llm_or_human": len(defect_tags) > 0,
        "defect_tags": defect_tags,
        "llm_cost_usd": 0.0,
    }
