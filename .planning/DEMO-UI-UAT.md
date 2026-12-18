# Phase-A Demo UI & Full Stack UAT (`DEMO-UI-UAT.md`)

**Verified:** 2026-12-18
**Status:** PASS (25/25 pytest + 4/4 Playwright E2E + `doctor.py` + `synapse status --morning`)

## Verification Results

| Check | Scope | Result | Evidence |
| --- | --- | --- | --- |
| `pytest -v` | Fail-closed allow-list toolbox, Stages 0–3, `/api/benchmarks`, `/api/demo/run-batch`, CLI | **PASS (25/25 in 6.39s)** | `tests/test_*.py` |
| `npx playwright test` | `desktop-1440`, `mobile-390`, `Approve/Reject`, `Benchmarks & Proof` real v2 numbers | **PASS (4/4 in 8.3s)** | `frontend/tests/stage3.spec.ts` |
| `python scripts/doctor.py` | Playbook manifest & `human-assisted` integrity | **PASS (`"ok": true`)** | `receipt_scanner`, `expense_reconciler`, `bank_reconciliation` |
| `python -m src.cli status --morning` | 3-part 7:00 AM Digest with v2 savings (`$0.029149 -> $0.008183`, `-71.9%`) | **PASS** | `SYNTHETIC_BENCHMARK_V2_100 · list-price estimate` |
