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


def normalize_receipt(record: dict) -> dict:
    vendor_norm, is_verified, baseline = normalize_vendor(record["vendor_raw"])
    needs_llm = False
    undecidable_reason = None

    try:
        total = normalize_currency(record.get("total_raw", record.get("total")))
    except ValueError as exc:
        total = round(float(record.get("total", 0.0)), 2)
        needs_llm = True
        undecidable_reason = f"ocr_currency_noise: {exc}"

    try:
        inv_norm = normalize_invoice_id(record["invoice_id_raw"])
    except ValueError as exc:
        inv_norm = record["invoice_id_raw"]
        needs_llm = True
        undecidable_reason = f"ocr_invoice_noise: {exc}"

    try:
        date_iso = normalize_date(record["date_raw"])
    except ValueError as exc:
        date_iso = record["date_raw"]
        needs_llm = True
        undecidable_reason = f"ocr_date_noise: {exc}"

    memo = str(record.get("memo", ""))
    if not is_verified and any(ch.isdigit() for ch in record["vendor_raw"]):
        needs_llm = True
        undecidable_reason = undecidable_reason or "fuzzy_ocr_vendor"
    elif any(k in memo.lower() for k in ("split", "partial", "smudge", "differed by", "verbal ok")):
        needs_llm = True
        undecidable_reason = undecidable_reason or "ambiguous_memo_or_split"
    elif "?" in str(record.get("total_raw", "")) or "O" in str(record.get("total_raw", "")) or "l" in str(record.get("invoice_id_raw", "")):
        needs_llm = True
        undecidable_reason = undecidable_reason or "ocr_character_noise"

    return {
        "record_id": record["record_id"],
        "benchmark": record.get("benchmark"),
        "vendor_raw": record["vendor_raw"],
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
