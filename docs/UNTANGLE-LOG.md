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

---

**Branch:** `chore/phase-b-hardening` (Phase-B Closeout)
**Scope:** `src/`, `benchmarks/`, `requirements.txt`

## 4. Phase-B Hardening & Security Audit
- **Upgraded vulnerable SynapseOS dependencies:** Updated `pypdf` (`6.14.2 -> 7.4.2`), `fastapi` (`0.135.3 -> 0.168.3`), `starlette` (`1.0.0 -> 1.11.2`), `python-dotenv` (`1.1.0 -> 1.2.4`), `pytest` (`8.4.2 -> 9.2.0`), and `cryptography` (`46.0.3 -> 51.0.1`), and pinned SynapseOS direct dependencies in `requirements.txt`.
- **Signed `0-Login` Approval Webhook (`src/api/server.py`):** Added `POST /api/webhooks/approval-action` reusing `src/subsystems/federation.py` (`verify_envelope` + 30s `NonceCache`), rejecting unsigned/invalid/stale (`401`) and replayed (`409`) requests, and proposing `PLAYBOOK.md` diffs without auto-applying.
- **`untangle-codebase` cleanup (`src/api/server.py`):** Extracted `_playbook_md_path`, `_diffs_dir`, and `_reject_and_propose` so `api_reject`, `webhook_approval_action`, and `api_message` share one path/diff/EMA helper without duplicating `PLAYBOOK.md` or `playbook_diffs/` path logic.

---

**Branch:** `chore/phase-c-audit` (Phase-C Final Audit)
**Scope:** `src/queen/`, `docs/SECURITY-AUDIT.md`, `README.md`

## 5. Phase-C `/ponytail-review` & `untangle-codebase`
- **Shared Queen runner helper (`src/queen/_common.py`):** Extracted `start_queen_task` (enforcing `MAX_REFLECTION_RETRIES = 2` and `autonomy_level = 'human-assisted'`) and `finalize_queen_task` (queuing `approval_queue` items with `queen_id`, logging `agent_runs`, and reading `get_reputation`) shared by `back_office.py`, `sales_ops.py`, and `marketing_ops.py`.
- **Preserved invariants:** Zero changes to CVXPY Nash Bargaining math (`src/subsystems/allocator.py`), EMA Trust formulas (`src/subsystems/trust.py`), HMAC federation (`src/subsystems/federation.py`), or any allow-list fail-closed `toolbox/` rules.
