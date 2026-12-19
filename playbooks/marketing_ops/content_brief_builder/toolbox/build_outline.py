"""Deterministic $0.00 content brief outline builder for Marketing Swarm Queen."""

from __future__ import annotations

import re

ALLOWED_TOPICS = {
    "invoice reconciliation",
    "bank reconciliation",
    "expense matching",
    "finance ops automation",
    "human-in-the-loop ai",
}

ALLOWED_KEYWORDS = {
    "automated invoice matching",
    "bank feed reconciliation",
    "finance ops governance",
    "deterministic receipt parsing",
    "approval queue workflow",
}

COMPETITOR_CLAIM_RE = re.compile(
    r"(\b\d+x\s+faster\b|better\s+than|beat\s+|competitor|vs\.?\s+[A-Z]\w+|\b\d+%\s+(?:faster|cheaper|better))",
    re.IGNORECASE,
)
PRICING_MENTION_RE = re.compile(r"(\$\s*\d+|/\s*mo\b|per\s+month|pricing\s+tier|discount)", re.IGNORECASE)
BRAND_DEVIATION_RE = re.compile(r"(guaranteed\s+roi|100%\s+autonomous|zero\s+human|miracle|narrative\s+draft)", re.IGNORECASE)


def build_outline(record: dict) -> dict:
    rec_id = str(record["record_id"])
    topic = str(record.get("topic", "")).strip().lower()
    keyword = str(record.get("keyword", "")).strip().lower()
    note = str(record.get("brief_note", "")).strip()

    defect_tags: list[str] = []
    if topic not in ALLOWED_TOPICS:
        defect_tags.append("unlisted_topic")
    if keyword not in ALLOWED_KEYWORDS:
        defect_tags.append("unlisted_keyword")
    if COMPETITOR_CLAIM_RE.search(note):
        defect_tags.append("unverified_competitor_claim")
    if PRICING_MENTION_RE.search(note):
        defect_tags.append("unapproved_pricing_mention")
    if BRAND_DEVIATION_RE.search(note) or any(ord(c) > 127 for c in note):
        defect_tags.append("brand_voice_or_narrative_escalation")

    outline = [
        f"H1: {topic.title()} ({keyword})",
        "H2: Problem Statement & Cost of Manual Review",
        "H2: Deterministic $0.00 Rules Before LLM Escalation",
        "H2: Human-Assisted Approval Queue & Competitor Gap Table",
    ]
    return {
        "record_id": rec_id,
        "topic": topic,
        "keyword": keyword,
        "outline": outline,
        "auto_publish": False,
        "needs_llm_or_human": len(defect_tags) > 0,
        "defect_tags": defect_tags,
        "llm_cost_usd": 0.0,
    }
