# SynapseOS v4.3 (Audited Baseline)

## What This Is

SynapseOS is an **AI Workforce Operating System** built around 7 Department Queens executing 96 modular Playbook Packages (`PLAYBOOK.md` + deterministic `$0.00` `toolbox/` scripts + `DONE MEANS` checklists) over a shared Second Brain, governed by five first-class OS subsystems (Allocator, Trust Layer, Federation, Tuner, Stability Lab).

Phase-A delivers **one focused commercial wedge**: **Back Office Finance-Ops Reconciliation** (`receipt_scanner/`, `expense_reconciler/`, `bank_reconciliation/`) sitting atop existing ledgers with a database-enforced `human-assisted` ceiling and mandatory human Approval Queue.

## Core Value

Verifiably reduce Finance-Ops reconciliation LLM cost and manual review effort through deterministic `$0.00` `toolbox/` execution, Nash Bargaining budget control, and bounded human-in-the-loop Playbook governance—without ever auto-committing ledger writes.

## Business Context

- **Customer**: Service businesses (3–15 person), AI implementation agencies, and finance/ops leads (50–200 person) needing auditable reconciliation.
- **Revenue model**: Monthly platform base + per-reconciled-batch/invoice outcome fee (verified savings share unlocked only after real/pilot dataset validation).
- **Success metric**: Measurable marginal USD, token, latency, and match-accuracy deltas across the 5-step ablation on the 100-record **Synthetic SMB Benchmark** (`SYNTHETIC_BENCHMARK_100`).
- **Strategy notes**: [synapseos_v4_3_master_report.md](file:///c:/Users/acer/Desktop/SynapseOS/docs/synapseos_v4_3_master_report.md) and [AGENTS.md](file:///c:/Users/acer/Desktop/SynapseOS/AGENTS.md).

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] **Stage 0 (Skeleton & Synthetic Benchmark)**: Repo layout, `workspace/finance-ops/`, SQLite schema with `CHECK (autonomy_level = 'human-assisted')`, `SYNTHETIC_BENCHMARK_100` (`ground_truth.json`), and `receipt_scanner/` + `$0.00` `toolbox/` + `pytest`.
- [ ] **Stage 1 (Minimal Wedge & Baseline)**: `expense_reconciler/`, `bank_reconciliation/` (with `$0.00` re-check pass), `scripts/doctor.py`, Back Office Queen runner, minimal Approval Queue, and unthrottled frontier baseline run.
- [ ] **Stage 2 (Control Plane, Stability Retest & Ablation)**: Real-USD Nash Bargaining Allocator (`f_min` equal-split fallback), Approval-Rate EMA trust layer, HMAC-SHA256 + 30s nonce replay cache, Stability Lab retest (`F_max=55` vs `152`, `K=0.5, 3.0, 8.0`), and 5-step ablation harness.
- [ ] **Stage 3 (Operator Console & Digest UI)**: 2-level zoom Map (`Overview Map` <-> `3-Pane Swarm Console`), optional UI Persona Layer, Live Per-Person Inspector Drawer, File-Touch Tree, Nightly Match table, `0-Login` approval cards, 7:00 AM Morning Digest, `synapse status --morning` CLI, and Monday Executive Brief.

### Out of Scope

- **Regulated HR / hiring / payroll AI** — excluded from Day 1 due to hiring-AI regulations and statutory payroll liability.
- **Lead-Gen / Cold-Calling & Local SEO** — excluded from Phase-A to protect commercial focus on Finance-Ops.
- **AI CEO meta-layer & wire-it-yourself node canvas** — rejected in favor of 7 isolated Queens + Folder-as-Handoff-Contract.
- **Auto-committing ledger writes** — forbidden by `CHECK (autonomy_level = 'human-assisted')`.
- **Phase-B/C Deferred Infrastructure in Stages 0–2** — Temporal, LangGraph, Supabase/PostgreSQL, Bifrost gateway, Graphiti, Graphfuse, and 3D Office UI (§7.5) are deferred.

## Context

- Legacy prototype code is archived in `archive/legacy_prototype/` and excluded from active scans/tests via `pytest.ini` (`norecursedirs = archive ...`).
- Stage 2 math/security modules (`allocator.py`, `reputation.py`, `federation.py`, `stability_test_harness.py`) are cataloged in `archive/ARCHIVE_MANIFEST.md` for clean cherry-picking.
- Models are read from `.env` (`FRONTIER_MODEL`, `CHEAP_MODEL`, `EMBEDDING_MODEL`); deprecated `gemini-2.5-*` and `text-embedding-004` are forbidden.

## Constraints

- **Safety**: SQLite `CHECK (autonomy_level = 'human-assisted')`; zero auto-commits; `rules.md` hard stops (duplicate invoices, >20% vendor spend spikes, missing POs, unverified vendors); drop findings `< 80%` confidence; escalate only `CRITICAL`/`HIGH`.
- **Reflection & Learning**: Max 2 self-correction retries on itemized `DONE MEANS` defect tags; max 6 learned instincts (`confidence >= 0.7`); proposed `PLAYBOOK.md` diffs require human sign-off.
- **Tech Stack**: Python (`FastAPI`, `SQLite`, `CVXPY`, `pytest`) for Stages 0–2; `Next.js`, `Tailwind`, `shadcn/ui`, `Playwright` for Stage 3 UI.
- **Honesty**: Label 100-record dataset `Synthetic SMB Benchmark`; report null results honestly; no external dollar-savings claims before real/pilot validation.

## Key Decisions

| Decision | Rationale | Outcome |
| --- | --- | --- |
| Coarse 4-phase roadmap aligned to Phase-A Stages 0–3 | Matches `AGENTS.md` §6 stage-gated relay and solo zero-to-one spine | — Pending |
| Archive legacy prototype in `archive/legacy_prototype/` | Preserves git history and Stage 2 cherry-pick sources without polluting Phase-A | ✓ Good |

---
*Last updated: 2026-12-12 after `/gsd-new-project --auto`*
