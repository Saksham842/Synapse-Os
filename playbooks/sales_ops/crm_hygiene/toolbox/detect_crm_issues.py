"""Deterministic $0.00 CRM hygiene checker for Sales Ops Queen."""

from __future__ import annotations

from collections import Counter


def detect_crm_issues(records: list[dict], confidence_threshold: float = 0.80) -> dict:
    key_counts = Counter(
        (str(r.get("account", "")).strip().lower(), str(r.get("contact_email", "")).strip().lower())
        for r in records
    )
    flags: list[dict] = []

    for r in records:
        rec_id = str(r["record_id"])
        findings: list[dict] = []

        days = int(r.get("days_since_activity", 0) or 0)
        if days > 14:
            findings.append({"tag": "stale_deal_gt_14d", "severity": "HIGH", "confidence": 0.95})
        if not str(r.get("next_step", "")).strip():
            findings.append({"tag": "missing_next_step", "severity": "HIGH", "confidence": 0.95})
        if not str(r.get("decision_maker", "")).strip():
            findings.append({"tag": "missing_decision_maker", "severity": "CRITICAL", "confidence": 0.95})

        dup_key = (str(r.get("account", "")).strip().lower(), str(r.get("contact_email", "")).strip().lower())
        if dup_key != ("", "") and key_counts[dup_key] > 1:
            findings.append({"tag": "duplicate_crm_account", "severity": "CRITICAL", "confidence": 0.98})

        kept = [f for f in findings if f["confidence"] >= confidence_threshold]
        if kept:
            flags.append(
                {
                    "record_id": rec_id,
                    "defect_tags": [f["tag"] for f in kept],
                    "severity": "CRITICAL" if any(f["severity"] == "CRITICAL" for f in kept) else "HIGH",
                    "confidence": min(f["confidence"] for f in kept),
                    "findings": kept,
                }
            )

    return {"flags": flags, "llm_cost_usd": 0.0}
