---
phase: release-v4.3-phase-d
tag: v4.3-phase-d
commit: f4e9cd4
status: passed
date: 2026-12-19
---

# SynapseOS v4.3 (Phases A–D) Pre-Release UAT

## Verification Checks

1. **Playbook & Secret Hygiene**
   - `python scripts/doctor.py`: `ok: true` across all 9 playbooks (`back_office`, `sales_ops`, `marketing_ops`).
   - `git ls-files .env .skills .agents`: empty (`0` tracked secret/tooling files).
   - `python -m pip_audit -r requirements.txt --no-deps`: `No known vulnerabilities found`.

2. **Guardrail Spot-Check (`/ponytail-review`)**
   - All 3 live Queens (`src/queen/`) enforce SQLite `CHECK (autonomy_level = 'human-assisted')`, allow-list fail-closed escalation, and zero automatic ledger writeback / outbound email / auto-publish paths.
   - Cross-Queen handoffs (`src/subsystems/multi_queen_coordinator.py`) and `POST /api/webhooks/approval-action` enforce HMAC-SHA256 + 30s nonce replay rejection.
   - 4 unwired rooms in `/api/overview`, `Office3D.tsx`, and `page.tsx` remain explicitly labeled `PLANNED · NO LIVE TELEMETRY` / `PLANNED / ILLUSTRATIVE NUMBERS`.

3. **Programmatic `README.md` Sync**
   - `scripts/update_readme_tables.py` reads `ablation_v2.json`, `v4_error_breakdown.json`, `last_round_evidence.json`, `stability_retest.json`, `stability_retest_capped.json`, `phase_c_3queen_contention.json`, and live Sales/Marketing hold-out results.
   - Includes exact scope line, `.\scripts\start_demo.ps1`, `pytest -v`, `python -m src.cli status --morning`, and explicit Limitations section.

4. **Full Gate Verification**
   - `pytest -v`: `48 passed, 1 warning in 6.62s`
   - `npm --prefix frontend run build`: compiled cleanly
   - `npx --prefix frontend playwright test --config=frontend/playwright.config.ts`: `9 passed (11.2s)`
   - Annotated tag `v4.3-phase-d` created at `f4e9cd4`.
