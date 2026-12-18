---
phase: phase-b-ingestion
status: passed
date: 2026-12-18
---

# Phase-B Real-World File Ingestion UAT

## Verification Checks

1. **Deterministic `$0.00` PDF & Bank CSV Ingestion (`pytest -v`)**
   - `tests/test_phase_b_ingestion.py` (5/5 passed) + full suite (`30 passed in 16.73s`).
   - Clean text PDF (`clean_receipt.pdf`) auto-parsed at `$0.00` LLM cost.
   - Scanned/empty PDF (`scanned_empty.pdf`) and multi-currency PDF (`multi_currency.pdf`) failed closed (`needs_llm_or_human = True`).
   - Messy bank CSV (`messy_bank.csv`) auto-detected `Posted Date`, `Merchant`, and `Debit`/`Credit` aliases.

2. **Playbook Health Check (`python scripts/doctor.py`)**
   - `receipt_scanner`, `expense_reconciler`, and `bank_reconciliation` all returned `ok: true`, `errors: []`.

3. **Pilot CLI Smoke Test (`python scripts/run_pilot_dataset.py --receipts-dir tests/fixtures --bank-csv tests/fixtures/messy_bank.csv --anonymize`)**
   - Initial direct CLI invocation caught `ModuleNotFoundError: No module named 'src'`; fixed by adding repo root to `sys.path` in `scripts/run_pilot_dataset.py`.
   - Re-run exited `0` with `autonomy_level: "human-assisted"`, `total_pdfs: 3`, `bank_rows: 2`, `auto_decided: 1`, `escalated: 2`, `llm_tokens: 0`, `cost_usd_list_price_estimate: 0.0`.

4. **API Upload Endpoint (`POST /api/finance/ingest`)**
   - Verified via `TestClient(app)`: rejects unsupported file types (`400`), accepts `.pdf`/`.csv` multipart uploads (`200`), and queues escalated items into `approval_queue`.
