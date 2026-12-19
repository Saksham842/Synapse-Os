"""Deterministic $0.00 SEO & GEO page auditor for Marketing Swarm Queen."""

from __future__ import annotations

import re

STRICT_URL_RE = re.compile(r"^https?://[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?:/[^\s]*)?$")


def audit_page(record: dict) -> dict:
    rec_id = str(record["record_id"])
    url = str(record.get("url", "")).strip()
    title = str(record.get("title", "")).strip()
    meta = str(record.get("meta_description", "")).strip()
    h1_count = int(record.get("h1_count", 0) or 0)
    broken_links = int(record.get("broken_links", 0) or 0)
    has_json_ld = bool(record.get("has_json_ld", False))
    has_canonical = bool(record.get("has_canonical", False))
    has_geo_block = bool(record.get("has_geo_answer_block", False))

    defect_tags: list[str] = []
    if any(ord(c) > 127 for c in url) or "xn--" in url.lower():
        defect_tags.append("non_ascii_spoofed_domain")
    elif not STRICT_URL_RE.match(url):
        defect_tags.append("invalid_url")

    if not (15 <= len(title) <= 65):
        defect_tags.append("title_length_out_of_range")
    if not (50 <= len(meta) <= 165):
        defect_tags.append("meta_length_out_of_range")
    if h1_count != 1:
        defect_tags.append("invalid_h1_hierarchy")
    if broken_links > 0:
        defect_tags.append("broken_links_detected")
    if not has_json_ld:
        defect_tags.append("missing_json_ld_schema")
    if not has_canonical:
        defect_tags.append("missing_canonical_tag")
    if not has_geo_block:
        defect_tags.append("missing_geo_answer_block")

    return {
        "record_id": rec_id,
        "url": url,
        "seo_geo_pass": len(defect_tags) == 0,
        "needs_llm_or_human": len(defect_tags) > 0,
        "defect_tags": defect_tags,
        "llm_cost_usd": 0.0,
    }
