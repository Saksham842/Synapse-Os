"""Deterministic $0.00 read-only UTM campaign attribution for Marketing Swarm Queen."""

from __future__ import annotations

import re

STRICT_UTM_RE = re.compile(r"^[A-Za-z0-9_-]{2,64}$")


def attribute_utm(record: dict, sales_qualified: list[dict] | None = None) -> dict:
    rec_id = str(record["record_id"])
    src = str(record.get("utm_source", "")).strip()
    med = str(record.get("utm_medium", "")).strip()
    camp = str(record.get("utm_campaign", "")).strip()
    touches = int(record.get("touch_count", 0) or 0)
    sales_id = str(record.get("sales_record_id", "")).strip()

    defect_tags: list[str] = []
    if not src or not med or not camp:
        defect_tags.append("missing_utm")
    elif not (STRICT_UTM_RE.match(src) and STRICT_UTM_RE.match(med) and STRICT_UTM_RE.match(camp)):
        defect_tags.append("malformed_utm_string")

    if touches > 1:
        defect_tags.append("multi_touch_attribution")
    elif touches <= 0:
        defect_tags.append("invalid_touch_count")

    sales_by_id = {str(s.get("record_id", "")): s for s in (sales_qualified or [])}
    matched_sale = sales_by_id.get(sales_id)
    if sales_id and matched_sale is None:
        defect_tags.append("unmatched_sales_record")

    budget = float(matched_sale.get("budget_usd", 0.0)) if matched_sale else 0.0
    return {
        "record_id": rec_id,
        "utm_source": src,
        "utm_medium": med,
        "utm_campaign": camp,
        "sales_record_id": sales_id,
        "attributed_budget_usd": budget if not defect_tags else 0.0,
        "auto_publish": False,
        "needs_llm_or_human": len(defect_tags) > 0,
        "defect_tags": defect_tags,
        "llm_cost_usd": 0.0,
    }
