# Roadmap: SynapseOS v4.3 (Phase-A)

## Overview

Phase-A executes the zero-to-one Finance-Ops Reconciliation spine across four coarse phases matching `AGENTS.md` §6 (Stages 0–3). Each phase uses Open GSD (`Plan -> Execute -> Verify`), Ponytail discipline, and `pytest`-first verification, with an `untangle-codebase` cleanup pass between Phase 3 (Stage 2) and Phase 4 (Stage 3).

## Phases

- [x] **Phase 1: Stage 0 — Skeleton & Synthetic Benchmark** (Days 1–2)
- [x] **Phase 2: Stage 1 — Minimal Wedge & Baseline** (Days 3–7)
- [x] **Phase 3: Stage 2 — Control Plane, Stability Retest & Ablation** (Weeks 2–3 · Days 8–21)
- [x] **Phase 4: Stage 3 — Operator Console & Digest UI** (Week 4)

## Phase Details

### Phase 1: Stage 0 — Skeleton & Synthetic Benchmark
**Goal**: Establish the Phase-A Python/SQLite repo skeleton, `workspace/finance-ops/` handoff contract, 100-record `SYNTHETIC_BENCHMARK_100` dataset with `ground_truth.json`, and `receipt_scanner/` with `$0.00` `toolbox/` and passing `pytest`.
**Depends on**: Clean v4.3 baseline (`AGENTS.md`, `archive/`, `pytest.ini`)
**Requirements**: STG0-01, STG0-02, STG0-03, STG0-04
**Success Criteria** (what must be TRUE):
  1. `pytest -v` passes with `archive/` excluded via `pytest.ini`.
  2. SQLite database enforces `CHECK (autonomy_level = 'human-assisted')`.
  3. `SYNTHETIC_BENCHMARK_100` generates 100 deterministic records + `ground_truth.json` in `workspace/finance-ops/inputs/`.
  4. `receipt_scanner/` normalizes inputs into `workspace/finance-ops/parsed/` using `$0.00` `toolbox/` before any LLM call.

### Phase 2: Stage 1 — Minimal Wedge & Baseline
**Goal**: Complete all 3 Back Office Playbook Packages, `scripts/doctor.py`, the Back Office Queen runner with bounded reflection, the minimal Approval Queue, and lock the unthrottled frontier baseline on `SYNTHETIC_BENCHMARK_100`.
**Depends on**: Phase 1
**Requirements**: STG1-01, STG1-02, STG1-03, STG1-04, STG1-05
**Success Criteria** (what must be TRUE):
  1. `python scripts/doctor.py` passes for all 3 `playbooks/back_office/*` packages.
  2. `expense_reconciler/` enforces `rules.md` hard stops, `>= 80%` confidence, and `CRITICAL`/`HIGH` gating; `bank_reconciliation/` runs its `$0.00` re-check pass.
  3. Minimal Approval Queue supports Approve / Reject (with reason) and proposes `PLAYBOOK.md` diffs without auto-committing ledger writes.
  4. `python benchmarks/run_baseline.py` records reproducible Baseline USD, tokens, latency, and accuracy in SQLite (strictly no Stage 3 UI).

### Phase 3: Stage 2 — Control Plane, Stability Retest & Ablation
**Goal**: Cherry-pick and harden the Allocator, Trust Layer, Federation nonce cache, and Stability Lab from `archive/`, and publish honest 5-step ablation receipts on `SYNTHETIC_BENCHMARK_100`.
**Depends on**: Phase 2
**Requirements**: STG2-01, STG2-02, STG2-03, STG2-04, STG2-05
**Success Criteria** (what must be TRUE):
  1. `allocator.py` arbitrates real USD/token budgets with clean equal-split fallback when `sum(f_min) > F_max`.
  2. `trust.py` updates Approval-Rate EMA (`0.9/0.1`), caps learnings (`<= 6`, `>= 0.7`), and `federation.py` enforces 30s stale + nonce replay protection.
  3. `stability_lab.py` runs `F_max=55` vs `152` across `K = 0.5, 3.0, 8.0` and reports the retest outcome honestly (pass or fail).
  4. `python benchmarks/run_ablation.py` reports marginal USD, tokens, latency, and accuracy deltas across all 5 rungs `(a)->(b)->(c)->(d)->(e)`.

### Phase 4: Stage 3 — Operator Console & Digest UI
**Goal**: Build the Next.js + Tailwind + shadcn/ui Operator Console, 2-level zoom Map, Inspector Drawer, `0-Login` approval cards, 7:00 AM Morning Digest, `synapse status --morning` CLI, and Monday Executive Brief after an `untangle-codebase` cleanup pass.
**Depends on**: Phase 3 (plus `untangle-codebase` pass logged in `docs/UNTANGLE-LOG.md`)
**Requirements**: STG3-01, STG3-02, STG3-03
**Success Criteria** (what must be TRUE):
  1. 2-level zoom Map (`Overview Map` <-> `3-Pane Swarm Console`) renders with `YOU · APPROVER` and `PLANNED / ILLUSTRATIVE NUMBERS` badges on the 6 unwired Queens.
  2. Persona Layer toggle preserves immutable Playbook IDs in audit logs; Inspector Drawer supports `PAUSE` and Manager-routed `MESSAGE`.
  3. Nightly Match table, `0-Login` approval cards, 7:00 AM Morning Digest, `synapse status --morning`, and Monday Executive Brief pass Playwright E2E checks.

## Progress

| Phase | Plans Complete | Status | Completed |
| --- | --- | --- | --- |
| 1. Stage 0 — Skeleton & Synthetic Benchmark | 1/1 | Complete | 2026-12-12 |
| 2. Stage 1 — Minimal Wedge & Baseline | 1/1 | Complete | 2026-12-12 |
| 3. Stage 2 — Control Plane, Stability Retest & Ablation | 1/1 | Complete | 2026-12-12 |
| 4. Stage 3 — Operator Console & Digest UI | 1/1 | Complete | 2026-12-12 |
