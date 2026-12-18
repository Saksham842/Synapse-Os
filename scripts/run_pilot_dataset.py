"""Phase-B Pilot Dataset Runner with PII anonymization and DB-enforced human-assisted ceiling."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.db import init_db
from src.paths import DEFAULT_DB, DEFAULT_WORKSPACE, ensure_toolbox_paths

ensure_toolbox_paths()

from ingest_files import ingest_bank_csv, ingest_pdf

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b")
ACCT_RE = re.compile(r"\b\d{8,16}\b")


def anonymize_text(text: str) -> str:
    text = EMAIL_RE.sub("[EMAIL]", text)
    text = PHONE_RE.sub("[PHONE]", text)
    text = ACCT_RE.sub("[ACCT]", text)
    return text


def anonymize_vendor(vendor: str) -> str:
    digest = hashlib.sha256(vendor.encode("utf-8")).hexdigest()[:8].upper()
    return f"VENDOR-{digest}"


def run_pilot_dataset(
    receipts_dir: Path,
    bank_csv: Path | None = None,
    anonymize: bool = False,
    output_root: Path = DEFAULT_WORKSPACE / "pilot_runs",
    db_path: Path = DEFAULT_DB,
) -> dict:
    run_id = f"PILOT-{uuid.uuid4().hex[:8]}"
    run_dir = output_root / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    pdfs = sorted(receipts_dir.glob("*.pdf"))
    parsed_records = [ingest_pdf(p) for p in pdfs]
    bank_rows = ingest_bank_csv(bank_csv) if bank_csv and bank_csv.exists() else []

    if anonymize:
        for rec in parsed_records:
            if "raw_text" in rec:
                rec["raw_text"] = anonymize_text(rec["raw_text"])
            if "memo" in rec:
                rec["memo"] = anonymize_text(rec["memo"])
            if rec.get("vendor_normalized"):
                rec["vendor_normalized"] = anonymize_vendor(rec["vendor_normalized"])
        for row in bank_rows:
            row["merchant"] = anonymize_vendor(row["merchant"])

    auto_decided = sum(1 for r in parsed_records if not r["needs_llm_or_human"])
    escalated_rows = [r for r in parsed_records if r["needs_llm_or_human"]]

    conn = init_db(db_path)
    conn.execute(
        "INSERT INTO tasks (id, playbook, status, autonomy_level) VALUES (?, 'pilot_ingestion', 'awaiting_approval', 'human-assisted')",
        (run_id,),
    )
    for r in escalated_rows:
        conn.execute(
            """
            INSERT INTO approval_queue (task_id, record_id, severity, defect_tags, autonomy_level, decision)
            VALUES (?, ?, 'HIGH', ?, 'human-assisted', 'pending')
            """,
            (run_id, r["record_id"], r.get("escalation_reason") or "needs_llm_or_human"),
        )
    pending_count = conn.execute("SELECT COUNT(*) FROM approval_queue WHERE decision = 'pending'").fetchone()[0]
    conn.commit()
    conn.close()

    (run_dir / "parsed_pdfs.json").write_text(json.dumps(parsed_records, indent=2), encoding="utf-8")
    (run_dir / "bank_rows.json").write_text(json.dumps(bank_rows, indent=2), encoding="utf-8")

    summary = {
        "run_id": run_id,
        "run_dir": str(run_dir),
        "autonomy_level": "human-assisted",
        "anonymized": anonymize,
        "total_pdfs": len(pdfs),
        "bank_rows": len(bank_rows),
        "auto_decided": auto_decided,
        "escalated": len(escalated_rows),
        "pending_approvals": pending_count,
        "llm_tokens": 0,
        "cost_usd_list_price_estimate": 0.0,
    }
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipts-dir", type=Path, required=True)
    parser.add_argument("--bank-csv", type=Path, default=None)
    parser.add_argument("--anonymize", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run_pilot_dataset(args.receipts_dir, args.bank_csv, anonymize=args.anonymize), indent=2))
