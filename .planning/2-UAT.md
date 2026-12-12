# Phase 2 (Stage 2) UAT Verification (`2-UAT.md`)

**Verified:** 2026-12-12
**Status:** PASS WITH DOCUMENTED FINDINGS (`K=8.0` oscillation `FAIL`, `a_baseline` `blocked_missing_api_key`)

## Verification Results

| Check | Scope | Result | Evidence |
| --- | --- | --- | --- |
| `pytest -v` | Stages 0–2 (`allocator.py`, `trust.py`, `federation.py`, `stability_lab.py`, `run_ablation.py`) | **PASS (15/15 in 16.36s)** | `tests/test_stage0_*.py`, `tests/test_stage1.py`, `tests/test_stage2.py` |
| `python scripts/doctor.py` | All 3 Back Office playbooks | **PASS (`"ok": true`)** | `receipt_scanner`, `expense_reconciler`, `bank_reconciliation` |
| Stability Lab Retest | `F_max=55.0` vs `152.0` across `K=0.5, 3.0, 8.0` | **REPORTED HONESTLY (`PASS` at `0.5, 3.0`; `FAIL` at `8.0`)** | `benchmarks/results/stability_retest.json` (`tail_spread=0.103313` at `K=8.0`) |
| 5-Step Ablation | `SYNTHETIC_BENCHMARK_100` rungs `(a)->(e)` | **PASS (`1.0000` at `$0.00` for `b..e`; `a` blocked on API key)** | `benchmarks/results/ablation_report.md` |
