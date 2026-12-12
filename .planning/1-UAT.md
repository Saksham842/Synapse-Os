# Phase 1 (Stage 1) UAT Verification (`1-UAT.md`)

**Verified:** 2026-12-12
**Status:** PASS WITH ONE BLOCKED ITEM (`STG1-05` live API run pending `GEMINI_API_KEY`)

## Verification Results

| Check | Scope | Result | Evidence |
| --- | --- | --- | --- |
| `pytest -v` | Stage 0 + Stage 1 TDD suite (`expense_reconciler`, `bank_reconciliation`, `doctor`, `back_office`, `cli_queue`, `run_baseline` evaluator) | **PASS (10/10 in 0.97s)** | `tests/test_stage0_*.py`, `tests/test_stage1.py` |
| `python scripts/doctor.py` | Manifest, `PLAYBOOK.md`, `toolbox/`, `human-assisted` ceiling across all 3 playbooks | **PASS (`"ok": true`)** | `receipt_scanner`, `expense_reconciler`, `bank_reconciliation` |
| `python -m src.queue.cli_queue list` | Minimal Approval Queue side-by-side escalation items (`human-assisted`) | **PASS (30 pending items listed)** | `workspace/finance-ops/synapse.db` |
| `benchmarks/results/baseline.json` | Unthrottled frontier baseline on `SYNTHETIC_BENCHMARK_100` | **BLOCKED (`blocked_missing_api_key`)** | `GEMINI_API_KEY` not set; no fabricated metrics |
