"""Deterministic $0.00 allow-list lead qualifier for Sales Ops Queen."""

from __future__ import annotations

import re

STRICT_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
STRICT_DOMAIN_RE = re.compile(r"^[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PERSONAL_DOMAINS = {"gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "icloud.com", "aol.com"}
ALLOWED_INDUSTRIES = {"Manufacturing", "Logistics", "Construction", "Healthcare", "SaaS", "Financial Services"}
AMBIGUOUS_NOTE_RE = re.compile(
    r"(maybe|unsure|tbd|depends|custom|msa|legal|redline|discount|%\s*off|off\s+list|rebate|waive|"
    r"\b(?:eur|gbp|cad|aud|jpy|inr|chf)\b|[€£¥₹])",
    re.IGNORECASE,
)


def _has_non_ascii(val: str) -> bool:
    return any(ord(c) > 127 for c in val)


def score_lead(record: dict) -> dict:
    rec_id = str(record["record_id"])
    company = str(record.get("company", "")).strip()
    email = str(record.get("email", "")).strip()
    domain = str(record.get("domain", "")).strip().lower()
    industry = str(record.get("industry", "")).strip()
    note = str(record.get("inbound_note", "")).strip()
    size = int(record.get("company_size", 0) or 0)
    budget = float(record.get("budget_usd", 0.0) or 0.0)

    defect_tags: list[str] = []
    if _has_non_ascii(email) or _has_non_ascii(domain) or "xn--" in domain:
        defect_tags.append("homoglyph_or_non_ascii_domain")
    if not STRICT_EMAIL_RE.match(email):
        defect_tags.append("malformed_email")
    if not STRICT_DOMAIN_RE.match(domain):
        defect_tags.append("invalid_domain")

    email_domain = email.split("@", 1)[1].lower() if "@" in email else ""
    if email_domain in PERSONAL_DOMAINS or domain in PERSONAL_DOMAINS:
        defect_tags.append("personal_domain_lead")
    elif email_domain and domain and email_domain != domain:
        defect_tags.append("email_domain_mismatch")

    if industry not in ALLOWED_INDUSTRIES:
        defect_tags.append("unlisted_industry")
    if not company or _has_non_ascii(company):
        defect_tags.append("invalid_company_name")
    if not note or len(note) > 120 or AMBIGUOUS_NOTE_RE.search(note):
        defect_tags.append("ambiguous_inbound_note")

    score = (40 if size >= 50 else 15) + (35 if budget >= 20000 else 10) + (25 if industry in ALLOWED_INDUSTRIES else 0)
    needs_escalation = len(defect_tags) > 0
    return {
        "record_id": rec_id,
        "company": company,
        "email": email,
        "domain": domain,
        "score": score,
        "qualified": (not needs_escalation) and score >= 75,
        "needs_llm_or_human": needs_escalation,
        "defect_tags": defect_tags,
        "llm_cost_usd": 0.0,
    }
