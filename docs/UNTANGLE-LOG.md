# Untangle Decision Log (`docs/UNTANGLE-LOG.md`)

**Branch:** `chore/untangle-pre-stage3` (between Stage 2 and Stage 3)
**Scope:** `src/`, `playbooks/`, `benchmarks/`, and `.agents/` security audit

## 1. Security & Config Audit (ECC)
- **`ecc-agentshield@1.6.0` scan (`.agents/`):** Grade `B (80/100)`, `0` critical, `0` high, `24` medium (upstream ECC agent markdown files `> 5000` chars), `1` info (`dangerously-skip-permissions` prohibition). `.claude/` not present.
- **`pip-audit`:** Not installed in the active Python environment (`CommandNotFoundException`); reported honestly.

## 2. `/ponytail-review` Findings & Fixes
- **Trust-boundary secret fallback (`src/subsystems/federation.py`):** Removed hardcoded `"synapseos_dev_secret"` default in `sign_envelope` / `verify_envelope`. Added `_resolve_secret()` to fail closed with `ValueError` unless `secret` is passed or `FEDERATION_SECRET` is set.
- **No-op reflection loop (`src/queen/back_office.py`):** Removed empty `while retries < max_retries` loop; preserved `max_retries <= 2` guard and direct escalation for deterministic `rules.md` hard stops.
- **Ledger-write safety:** Verified `src/queue/cli_queue.py` (`approve_item` / `reject_item`) and `src/db.py` (`CHECK (autonomy_level = 'human-assisted')`) never auto-commit ledger writes or auto-apply `PLAYBOOK.md` diffs.

## 3. `untangle-codebase` Refactoring Decisions
- **Eliminated duplicated `sys.path` & workspace path boilerplate:** Extracted `src/paths.py` (`DEFAULT_WORKSPACE`, `DEFAULT_DB`, `ensure_toolbox_paths()`) shared by `src/queen/back_office.py` and `benchmarks/run_ablation.py`.
- **Preserved invariants:** Zero changes to CVXPY Nash Bargaining math (`src/subsystems/allocator.py`), EMA Trust formulas (`src/subsystems/trust.py`), or Stability Lab (`src/subsystems/stability_lab.py`).
- **Verification:** `pytest -v --tb=short` passes all 15 tests unchanged.
