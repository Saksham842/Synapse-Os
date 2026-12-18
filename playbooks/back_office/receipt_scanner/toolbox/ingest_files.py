"""Phase-B Deterministic $0.00 File Ingestion for real PDFs and messy bank CSVs."""

from __future__ import annotations

import csv
import re
from pathlib import Path

from pypdf import PdfReader

from parse_normalize import FOREIGN_CURRENCY_RE, normalize_date, normalize_receipt

VENDOR_LINE_RE = re.compile(r"Vendor\s*:\s*(.+)", re.IGNORECASE)
INV_LINE_RE = re.compile(r"Invoice(?:\s*ID)?\s*:\s*([^\s\r\n]+)", re.IGNORECASE)
DATE_LINE_RE = re.compile(r"Date\s*:\s*([^\r\n]+)", re.IGNORECASE)
TOTAL_LINE_RE = re.compile(r"Total\s*:\s*([^\r\n]+)", re.IGNORECASE)
PO_LINE_RE = re.compile(r"PO\s*:\s*([^\s\r\n]+)", re.IGNORECASE)


def ingest_pdf(pdf_path: Path) -> dict:
    reader = PdfReader(str(pdf_path))
    raw_text = "\n".join((page.extract_text() or "") for page in reader.pages).strip()

    if not raw_text:
        return {
            "record_id": pdf_path.stem,
            "source_file": pdf_path.name,
            "needs_llm_or_human": True,
            "escalation_reason": "empty_or_scanned_pdf",
            "llm_cost_usd": 0.0,
        }

    reasons: list[str] = []
    if FOREIGN_CURRENCY_RE.search(raw_text):
        reasons.append("multiple_or_non_ledger_currency")

    v_m = VENDOR_LINE_RE.search(raw_text)
    i_m = INV_LINE_RE.search(raw_text)
    d_m = DATE_LINE_RE.search(raw_text)
    t_m = TOTAL_LINE_RE.search(raw_text)
    po_m = PO_LINE_RE.search(raw_text)

    if not (v_m and i_m and d_m and t_m):
        reasons.append("partial_regex_extraction")
        return {
            "record_id": pdf_path.stem,
            "source_file": pdf_path.name,
            "raw_text": raw_text,
            "needs_llm_or_human": True,
            "escalation_reason": ";".join(dict.fromkeys(reasons)),
            "llm_cost_usd": 0.0,
        }

    total_raw = t_m.group(1).strip()
    stub = {
        "record_id": pdf_path.stem,
        "vendor_raw": v_m.group(1).strip(),
        "invoice_id_raw": i_m.group(1).strip(),
        "date_raw": d_m.group(1).strip(),
        "subtotal": 0.0,
        "tax": 0.0,
        "total_raw": total_raw,
        "total": 0.0,
        "po_ref": po_m.group(1).strip() if po_m else None,
        "memo": " ".join(line.strip() for line in raw_text.splitlines() if line.strip()),
    }
    norm = normalize_receipt(stub)
    norm["subtotal"] = norm["total"]
    norm["source_file"] = pdf_path.name

    if norm["needs_llm"] and norm["undecidable_reason"]:
        reasons.append(norm["undecidable_reason"])

    norm["needs_llm_or_human"] = len(reasons) > 0
    norm["escalation_reason"] = ";".join(dict.fromkeys(reasons)) if reasons else None
    return norm


def _pick_col(headers: list[str], aliases: tuple[str, ...]) -> str | None:
    low_map = {h.strip().lower(): h for h in headers}
    for a in aliases:
        if a in low_map:
            return low_map[a]
    return None


def ingest_bank_csv(csv_path: Path) -> list[dict]:
    with csv_path.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        headers = list(reader.fieldnames or [])
        date_col = _pick_col(headers, ("posted date", "posted_date", "date", "transaction date"))
        desc_col = _pick_col(headers, ("merchant", "description", "payee", "vendor"))
        amt_col = _pick_col(headers, ("amount",))
        debit_col = _pick_col(headers, ("debit",))
        credit_col = _pick_col(headers, ("credit",))

        rows: list[dict] = []
        for idx, row in enumerate(reader, start=1):
            raw_date = str(row.get(date_col, "") if date_col else "").strip()
            posted_date = normalize_date(raw_date)
            merchant = str(row.get(desc_col, "") if desc_col else "").strip()

            if amt_col and str(row.get(amt_col, "")).strip():
                amt = round(float(str(row[amt_col]).replace("$", "").replace(",", "")), 2)
            else:
                deb = float(str(row.get(debit_col, "") or 0).replace("$", "").replace(",", "") or 0)
                cred = float(str(row.get(credit_col, "") or 0).replace("$", "").replace(",", "") or 0)
                amt = round(deb - cred, 2)

            rows.append(
                {
                    "bank_tx_id": f"PILOT-BNK-{idx:03d}",
                    "posted_date": posted_date,
                    "merchant": merchant,
                    "amount": amt,
                    "llm_cost_usd": 0.0,
                }
            )
    return rows
