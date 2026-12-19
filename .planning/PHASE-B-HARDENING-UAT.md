---
phase: phase-b-hardening
tag: v4.3-phase-b
commit: 6ee86fa
status: passed
date: 2026-12-19
---

# Phase-B Hardening & Closeout UAT

## Verification Checks

1. **Signed `0-Login` Approval Webhook (`POST /api/webhooks/approval-action`)**
   - Verified in [test_phase_b_webhooks.py](file:///c:/Users/acer/Desktop/SynapseOS/tests/test_phase_b_webhooks.py) (`3 passed`):
     - Valid HMAC-SHA256 signed `approve` succeeds (`200`, `ledger_auto_writeback: false`).
     - Replayed envelope within 30s rejected with `409`.
     - Valid Slack Block Kit `reject` with reason writes proposed diff under `workspace/finance-ops/review/playbook_diffs/` (`auto_applied: false`).
     - Unsigned, invalid-signature, and stale (`> 30s`) envelopes rejected with `401`.

2. **Dependency Security Audit (`pip-audit`)**
   - Upgraded `pypdf`, `fastapi`, `starlette`, `python-dotenv`, `pytest`, and `cryptography`, pinned in `requirements.txt`.
   - `python -m pip_audit -r requirements.txt --no-deps`: `No known vulnerabilities found`.

3. **Untangle Cleanup (`docs/UNTANGLE-LOG.md`)**
   - Extracted `_playbook_md_path`, `_diffs_dir`, and `_reject_and_propose` in `src/api/server.py` without altering CVXPY, EMA, or Stability Lab invariants.

4. **Full Gate Check**
   - `pytest -v`: `33 passed, 1 warning in 8.74s`
   - `python scripts/doctor.py`: `ok: true` across all 3 playbooks
   - `python -m src.cli status --morning`: `100 receipts`, `97 expense / 100 bank matched`, `57 pending approvals (USD saved: $0.0210)`
   - `npx --prefix frontend playwright test --config=frontend/playwright.config.ts`: `5 passed (7.6s)`
   - Merged `chore/phase-b-hardening` into `main` (`6ee86fa`) and created annotated tag `v4.3-phase-b`.
