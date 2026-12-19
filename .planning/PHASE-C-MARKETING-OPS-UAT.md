---
phase: phase-c-marketing-ops
commit: 033eb2c
status: passed
date: 2026-12-19
---

# Phase-C Office #3 (Marketing Swarm Queen) UAT

## Verification Checks

1. **Workspace & Policy Contract (`workspace/marketing-ops/`)**
   - `workspace/marketing-ops/company/rules.md` enforces `human-assisted` ceiling, `NEVER auto-publish`, `Memory Is Unreviewed Context, Not Policy`, and hard stops for unverified competitor claims, unapproved pricing mentions, and brand-voice deviations.
   - Handoff folders present: `inputs/`, `audits/`, `briefs/`, `attribution/`, `review/playbook_diffs/`.

2. **Three Marketing Ops Playbook Packages (`playbooks/marketing_ops/`)**
   - `seo_geo_auditor` (`toolbox/audit_page.py`), `content_brief_builder` (`toolbox/build_outline.py`), `campaign_attribution` (`toolbox/attribute_utm.py`).
   - `python scripts/doctor.py`: `ok: true` across all 9 playbooks (3 Back Office + 3 Sales Ops + 3 Marketing Ops).

3. **Marketing Queen Runner & Read-Only Attribution (`src/queen/marketing_ops.py`, `scripts/generate_marketing_fixtures.py`)**
   - `python -m src.queen.marketing_ops`: `queen_id: "marketing_ops"`, `autonomy_level: "human-assisted"`, `auto_decided: 48`, `escalated_count: 12`, `v1_confident_wrong: 0`, `holdout_confident_wrong: 0`, `holdout_escalation_recall: 1.0`, `llm_cost_usd: 0.0`.
   - Read-only join against `workspace/sales-ops/qualified/qualified_leads.json` verified untouched in `tests/test_phase_c_marketing_ops.py`.

4. **Test Suite (`pytest -v`)**
   - `45 passed, 1 warning in 7.21s` (including all 6 tests in `tests/test_phase_c_marketing_ops.py`).
