# Requirements: SynapseOS v4.3 (Phase-A)

**Defined:** 2026-12-12
**Core Value:** Verifiably reduce Finance-Ops reconciliation LLM cost and manual review effort through deterministic `$0.00` `toolbox/` execution, Nash Bargaining budget control, and bounded human-in-the-loop Playbook governance—without ever auto-committing ledger writes.

## v1 Requirements (Phase-A)

### Stage 0 — Skeleton & Synthetic Benchmark
- [x] **STG0-01**: Scaffold Phase-A repo layout (`src/`, `playbooks/back_office/`, `workspace/finance-ops/`, `scripts/`, `benchmarks/`, `tests/`) with `.env` model configuration (`FRONTIER_MODEL`, `CHEAP_MODEL`, `EMBEDDING_MODEL`; zero `gemini-2.5-*` or `text-embedding-004`).
- [x] **STG0-02**: Create SQLite schema (`tasks`, `agent_runs`, `reputation`, `approval_queue`) enforcing `CHECK (autonomy_level = 'human-assisted')` and zero auto-commit ledger writes.
- [x] **STG0-03**: Build deterministic 100-record **Synthetic SMB Benchmark** generator (`SYNTHETIC_BENCHMARK_100`) producing `workspace/finance-ops/inputs/{receipts.json, bank_feed.csv, ledger_invoices.json, ground_truth.json}` with deliberate duplicates, >20% vendor spend spikes, tax/rounding deltas, split payments, and missing POs.
- [x] **STG0-04**: Implement `playbooks/back_office/receipt_scanner/` (`PLAYBOOK.md`, `$0.00` `toolbox/`, `manifest.json`) writing normalized outputs to `workspace/finance-ops/parsed/`, with `pytest` unit tests.

### Stage 1 — Minimal Wedge & Baseline
- [x] **STG1-01**: Implement `playbooks/back_office/expense_reconciler/` (`PLAYBOOK.md`, `$0.00` `toolbox/`, `manifest.json`) enforcing `rules.md` human-interrupt hard stops (duplicate invoices, >20% vendor spend spikes, missing POs, unverified vendors), `>= 80%` confidence filtering, and `CRITICAL`/`HIGH` severity gating.
- [x] **STG1-02**: Implement `playbooks/back_office/bank_reconciliation/` (`PLAYBOOK.md`, `$0.00` `toolbox/`, `manifest.json`) including the `$0.00` deterministic re-check pass over prior unresolved exceptions when new rows arrive.
- [x] **STG1-03**: Implement `scripts/doctor.py` verifying all `playbooks/back_office/*/manifest.json` packages and workspace contracts, plus the Back Office Queen runner with Folder-as-Handoff-Contract (`inputs/ -> parsed/ -> reconciled/ -> exceptions/ -> review/checklist.md`) and bounded reflection loop (max 2 retries on itemized defect tags).
- [x] **STG1-04**: Build the **minimal** Approval Queue (FastAPI + minimal side-by-side UI) displaying conflicting source records, `DONE MEANS` results, and `Approve` / `Reject (with reason)` actions, plus `review/playbook_diffs/` diff proposal on rejection (strictly NO Stage 3 UI).
- [x] **STG1-05**: Implement `benchmarks/run_baseline.py` running all 100 `SYNTHETIC_BENCHMARK_100` records through an unthrottled frontier model and recording Baseline USD, tokens, latency, and match accuracy in SQLite.

### Stage 2 — Control Plane, Stability Retest & Ablation
- [x] **STG2-01**: Cherry-pick and adapt `src/subsystems/allocator.py` (CVXPY Nash Bargaining over real USD/token batch budgets, `V_i_eff = R_i * V_i_claimed`, equal-split fallback + logging when `sum(f_min) > F_max`).
- [x] **STG2-02**: Implement `src/subsystems/trust.py` with per-playbook Approval-Rate EMA (`R(t+1) = 0.9 * R(t) + 0.1 * approved(t)`, `R(0) = 1.0`), multi-Queen accuracy EMA, Thompson tier routing, and confidence-capped learnings (max 6 items, `confidence >= 0.7`).
- [x] **STG2-03**: Cherry-pick and harden `src/subsystems/federation.py` with HMAC-SHA256 verification, 30-second stale-message rejection, and a 30-second TTL nonce/message-ID replay cache.
- [x] **STG2-04**: Implement `src/subsystems/stability_lab.py` adding a deterministic fixed-trace Sales Queen competing against Back Office under oversubscription (`F_max = 55` vs. demand `152`), testing contention-index damping across `K = 0.5, 3.0, 8.0` and reporting the retest result honestly (pass or fail).
- [x] **STG2-05**: Implement `benchmarks/run_ablation.py` executing the 5-step ablation on `SYNTHETIC_BENCHMARK_100`: `(a) baseline -> (b) +toolbox/ -> (c) +tier routing -> (d) +optional LLMLingua-2 compression (strictly bypassing numbers, dates, currencies, IDs, SQL, JSON schemas) -> (e) +Allocator ON vs OFF`, reporting marginal USD, tokens, latency, and accuracy deltas.

### Stage 3 — Operator Console & Digest UI
- [x] **STG3-01**: Build the Next.js + Tailwind + shadcn/ui 2-level zoom Workforce Map (`Overview Map` with `YOU · APPROVER` node <-> `3-Pane Swarm Console`), marking the 6 unwired Queens explicitly as `PLANNED / ILLUSTRATIVE NUMBERS`.
- [x] **STG3-02**: Implement optional UI Persona Layer (toggleable, immutable Playbook IDs in audit logs), Live Per-Person Inspector Drawer (`DOING NOW`, `PAUSE`, Manager-routed `MESSAGE`), File-Touch Tree, Nightly Match table, and Context-Specific Ask cards.
- [x] **STG3-03**: Implement `0-Login` Slack/email approval cards, 3-part 7:00 AM Morning Digest (`1. What came in` / `2. What went out` / `3. What needs your yes` + USD saved), `synapse status --morning` CLI, and Monday Executive Brief, verified with Playwright E2E tests.

## v2 Requirements (Phase-B / Phase-C — Deferred)

- **PHB-01**: Temporal durable workflows (7-day approval pauses) and LangGraph manager orchestration.
- **PHB-02**: Self-hosted Supabase (PostgreSQL 16 + pgvector + RLS verified via `pgTAP`), Redis 7 pub/sub, Bifrost gateway, and OpenFeature/`flagd`.
- **PHC-01**: Graphiti temporal memory, Ruflo HNSW Second Brain, GraphSAGE priority ranker, autoencoder anomaly detector, and online GA+GWO Tuner.
- **PHC-02**: Rollout of remaining 6 Queens / 93 Playbooks and optional 3D Interactive Agent Office UI (§7.5).

## Out of Scope

| Feature | Reason |
| --- | --- |
| Regulated HR / hiring / payroll AI | Hiring-AI regulations and statutory payroll liability; excluded from Day 1 |
| Lead-Gen / Cold-Calling & Local SEO | Excluded to preserve Phase-A Finance-Ops wedge focus |
| AI CEO meta-layer & wire-it-yourself node canvas | Replaced by 7 isolated Queens + Folder-as-Handoff-Contract |
| Auto-committing ledger writes | Prohibited by `CHECK (autonomy_level = 'human-assisted')` |
| Embedding `ECC` or multi-tenant `n8n` in SaaS runtime | License & security boundaries (`AGENTS.md` §5) |

## Traceability

| Requirement | Phase | Status |
| --- | --- | --- |
| STG0-01 | Phase 1: Stage 0 — Skeleton & Synthetic Benchmark | Complete |
| STG0-02 | Phase 1: Stage 0 — Skeleton & Synthetic Benchmark | Complete |
| STG0-03 | Phase 1: Stage 0 — Skeleton & Synthetic Benchmark | Complete |
| STG0-04 | Phase 1: Stage 0 — Skeleton & Synthetic Benchmark | Complete |
| STG1-01 | Phase 2: Stage 1 — Minimal Wedge & Baseline | Complete |
| STG1-02 | Phase 2: Stage 1 — Minimal Wedge & Baseline | Complete |
| STG1-03 | Phase 2: Stage 1 — Minimal Wedge & Baseline | Complete |
| STG1-04 | Phase 2: Stage 1 — Minimal Wedge & Baseline | Complete |
| STG1-05 | Phase 2: Stage 1 — Minimal Wedge & Baseline | Complete (live run pending API key) |
| STG2-01 | Phase 3: Stage 2 — Control Plane, Stability Retest & Ablation | Complete |
| STG2-02 | Phase 3: Stage 2 — Control Plane, Stability Retest & Ablation | Complete |
| STG2-03 | Phase 3: Stage 2 — Control Plane, Stability Retest & Ablation | Complete |
| STG2-04 | Phase 3: Stage 2 — Control Plane, Stability Retest & Ablation | Complete |
| STG2-05 | Phase 3: Stage 2 — Control Plane, Stability Retest & Ablation | Complete |
| STG3-01 | Phase 4: Stage 3 — Operator Console & Digest UI | Complete |
| STG3-02 | Phase 4: Stage 3 — Operator Console & Digest UI | Complete |
| STG3-03 | Phase 4: Stage 3 — Operator Console & Digest UI | Complete |

**Coverage:**
- v1 requirements: 17 total
- Mapped to phases: 17
- Unmapped: 0

---
*Requirements defined: 2026-12-12*
*Last updated: 2026-12-12 after `/gsd-new-project --auto`*
