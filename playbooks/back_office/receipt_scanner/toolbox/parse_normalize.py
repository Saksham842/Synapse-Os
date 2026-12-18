"""Deterministic $0.00 receipt parser and normalizer for receipt_scanner."""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

VENDOR_ALIASES: dict[str, tuple[str, float]] = {
    "apex lumber": ("Apex Lumber & Supply", 2400.0),
    "metro elec": ("Metro Electrical Wholesale", 1800.0),
    "valley plumbing": ("Valley Plumbing Supply", 1200.0),
    "shell fleet": ("Shell Fleet", 950.0),
    "chevron": ("Chevron Commercial", 650.0),
    "sunbelt": ("Sunbelt Rentals", 1500.0),
    "home depot pro": ("Home Depot Pro", 800.0),
    "jobber": ("Jobber", 249.0),
    "quickbooks": ("QuickBooks Online", 99.0),
}


def normalize_date(raw: str) -> str:
    text = raw.strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%b %d, %Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            continue
    raise ValueError(f"Unparseable date: {raw!r}")


def normalize_currency(raw: str | float | int) -> float:
    if isinstance(raw, (int, float)):
        return round(float(raw), 2)
    cleaned = re.sub(r"[^0-9.\-]", "", str(raw))
    if not cleaned:
        raise ValueError(f"Unparseable currency: {raw!r}")
    return round(float(cleaned), 2)


def normalize_vendor(raw: str) -> tuple[str, bool, float | None]:
    low = raw.strip().lower()
    for key, (canon, baseline) in VENDOR_ALIASES.items():
        if key in low:
            return canon, True, baseline
    return raw.strip().title(), False, None


def normalize_invoice_id(raw: str) -> str:
    match = re.search(r"(\d+)", raw.strip())
    if not match:
        raise ValueError(f"Unparseable invoice ID: {raw!r}")
    return f"INV-{match.group(1)}"


STRICT_USD_RE = re.compile(r"^(?:USD\s+)?\$?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{1,2})?$")
STRICT_INV_RE = re.compile(r"^INV[-\s]?\d+(?:-\d+)?$", re.IGNORECASE)
FOREIGN_CURRENCY_RE = re.compile(r"(\b(?:CAD|EUR|GBP|AUD|JPY|INR|CHF|MXN|US\$)\b|[€£¥₹])", re.IGNORECASE)
CREDIT_KEYWORDS = ("credit", "refund", "reversal", "chargeback", "void", "discount", "%")
POLICY_DATE_MIN = "2026-01-01"
POLICY_DATE_MAX = "2026-12-31"


def normalize_receipt(record: dict) -> dict:
    vendor_raw = str(record["vendor_raw"])
    inv_raw = str(record["invoice_id_raw"])
    date_raw = str(record["date_raw"])
    total_raw = str(record.get("total_raw", record.get("total", "")))
    memo = str(record.get("memo", ""))

    vendor_norm, is_verified, baseline = normalize_vendor(vendor_raw)
    reasons: list[str] = []

    # Allow-list auto-decide: ONLY exact verified vendor + strict schema + policy date window + ledger currency
    if not is_verified:
        reasons.append("vendor_not_in_allowlist")
    if any(ord(c) > 127 for c in vendor_raw) or "&amp;" in vendor_raw or "&lt;" in vendor_raw:
        reasons.append("non_ascii_or_encoded_vendor")
    if FOREIGN_CURRENCY_RE.search(total_raw):
        reasons.append("non_ledger_currency")
    if any("\n" in s or "\r" in s or "\t" in s for s in (vendor_raw, inv_raw, date_raw, total_raw, memo)):
        reasons.append("multiline_field")
    if float(record.get("total", 0.0)) < 0 or any(k in memo.lower() for k in CREDIT_KEYWORDS):
        reasons.append("credit_or_negative")

    if not STRICT_USD_RE.match(total_raw.strip()):
        reasons.append("strict_schema_currency")
    try:
        total = normalize_currency(record.get("total_raw", record.get("total")))
    except ValueError:
        total = round(float(record.get("total", 0.0)), 2)
        reasons.append("strict_schema_currency")

    if not STRICT_INV_RE.match(inv_raw.strip()):
        reasons.append("strict_schema_invoice_id")
    try:
        inv_norm = normalize_invoice_id(inv_raw)
    except ValueError:
        inv_norm = inv_raw
        reasons.append("strict_schema_invoice_id")

    try:
        date_iso = normalize_date(date_raw)
        if not (POLICY_DATE_MIN <= date_iso <= POLICY_DATE_MAX):
            reasons.append("date_outside_policy_window")
    except ValueError:
        date_iso = date_raw
        reasons.append("strict_schema_date")

    if any(k in memo.lower() for k in ("split", "partial", "smudge", "differed by", "verbal ok")):
        reasons.append("ambiguous_memo_or_split")
    if "l" in inv_raw and inv_raw.lower().startswith("inv-l"):
        reasons.append("ocr_character_noise")

    needs_llm = len(reasons) > 0
    undecidable_reason = ";".join(dict.fromkeys(reasons)) if reasons else None

    return {
        "record_id": record["record_id"],
        "benchmark": record.get("benchmark"),
        "vendor_raw": vendor_raw,
        "vendor_normalized": vendor_norm,
        "vendor_verified": is_verified,
        "vendor_baseline": baseline,
        "invoice_id_normalized": inv_norm,
        "date_iso": date_iso,
        "subtotal": round(float(record["subtotal"]), 2),
        "tax": round(float(record["tax"]), 2),
        "total": total,
        "po_ref": record.get("po_ref"),
        "memo": memo,
        "needs_llm": needs_llm,
        "undecidable_reason": undecidable_reason,
        "llm_cost_usd": 0.0,
    }


def run_parse_normalize(input_path: Path, output_path: Path) -> list[dict]:
    payload = json.loads(input_path.read_text(encoding="utf-8"))
    normalized = [normalize_receipt(r) for r in payload["records"]]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps({"benchmark": payload.get("benchmark"), "llm_cost_usd": 0.0, "records": normalized}, indent=2),
        encoding="utf-8",
    )
    return normalized


if __name__ == "__main__":
    run_parse_normalize(
        Path("workspace/finance-ops/inputs/receipts.json"),
        Path("workspace/finance-ops/parsed/parsed_receipts.json"),
    )
