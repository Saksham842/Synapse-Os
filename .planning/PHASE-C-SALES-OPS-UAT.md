---
phase: phase-c-sales-ops
commit: 84ca78f
status: passed
date: 2026-12-19
---

# Phase-C Office #2 (Sales Ops Queen) UAT

## Verification Checks

1. **Workspace & Policy Contract (`workspace/sales-ops/`)**
   - `workspace/sales-ops/company/rules.md` enforces `human-assisted` ceiling, `NEVER auto-send outbound emails or proposals`, and hard stops for discount `>10%`, custom legal/MSA terms, missing decision-maker contact, and duplicate CRM accounts.
   - Handoff folders present: `inputs/`, `qualified/`, `proposals/`, `crm_flags/`, `review/playbook_diffs/`.

2. **Three Sales Ops Playbook Packages (`playbooks/sales_ops/`)**
   - `lead_qualifier` (`toolbox/score_lead.py`), `proposal_drafter` (`toolbox/assemble_quote.py`), `crm_hygiene` (`toolbox/detect_crm_issues.py`).
   - `python scripts/doctor.py`: `ok: true` across all 6 playbooks (3 Back Office + 3 Sales Ops).

3. **Sales Ops Queen Runner & Hold-Out (`src/queen/sales_ops.py`, `scripts/generate_sales_fixtures.py`)**
   - `python -m src.queen.sales_ops`: `queen_id: "sales_ops"`, `autonomy_level: "human-assisted"`, `auto_decided: 48`, `escalated_count: 12`, `v1_confident_wrong: 0`, `holdout_confident_wrong: 0`, `holdout_escalation_recall: 1.0`, `llm_cost_usd: 0.0`.
   - SQLite `approval_queue` rows tagged `queen_id = 'sales_ops'` with `CHECK (autonomy_level = 'human-assisted')`.

4. **Test Suite (`pytest -v`)**
   - `39 passed, 1 warning in 7.44s` (including all 6 tests in `tests/test_phase_c_sales_ops.py`).
