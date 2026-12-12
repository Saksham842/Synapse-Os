# SynapseOS v4.3 — Binding Engineering Contract (`AGENTS.md`)

Every coding agent working in this repository MUST treat this document as the binding engineering contract for **SynapseOS v4.3 (Audited Baseline)**.

---

## 1. Project Identity & Commercial Wedge

- **Product:** SynapseOS v4.3 (Audited Baseline) — AI Workforce Operating System (7 Department Queens, 96 Playbook Packages over a shared Second Brain).
- **Sole Phase-A Beachhead:** Back Office Finance-Ops Reconciliation:
  - Invoice and receipt parsing
  - Expense matching
  - Bank reconciliation
  - Cost leak detection
- **Hard Exclusions (NEVER build in Phase-A):**
  - Regulated HR / hiring / payroll AI
  - Lead-Gen / Cold-Calling
  - Local SEO
  - AI CEO meta-layer above Queens
  - Wire-it-yourself node canvas
  - Auto-committing ledger writes

---

## 2. Core Architecture & Folder-as-Handoff-Contract

- **Isolated Execution:** One Back Office Queen running **3 fresh-context Playbook Packages** (`receipt_scanner/`, `expense_reconciler/`, `bank_reconciliation/`). **Never** spin up 96 stateful agents.
- **Exact Workspace Paths (`workspace/finance-ops/`):**
  - `company/` — `company.md`, `rules.md` (plain versioned policy files)
  - `inputs/` — `receipts.json`, `bank_feed.csv`, `ledger_invoices.json`, `ground_truth.json`
  - `parsed/` — normalized outputs from `receipt_scanner/`
  - `reconciled/` — matched outputs from `expense_reconciler/` and `bank_reconciliation/`
  - `exceptions/` — flagged anomalies and escalated items
  - `review/checklist.md` — visible `DONE MEANS` verification log gating the Approval Queue
  - `review/playbook_diffs/` — proposed `PLAYBOOK.md` diffs awaiting human sign-off
- **Playbook Package Structure (`playbooks/back_office/<name>/`):**
  - `PLAYBOOK.md` — structured into `GOAL`, `STEPS`, `RULES`, `DONE MEANS`
  - `toolbox/` — deterministic `$0.00` Python scripts that run **BEFORE** any LLM call
  - `manifest.json` — package metadata verified by `scripts/doctor.py` health checks
- **Archive Isolation:**
  - Never import from, modify, lint, or run tests inside `archive/` (enforced by `pytest.ini` `norecursedirs = archive ...`).
  - Only exception: explicitly cherry-picking Stage 2 math/security modules listed in `archive/ARCHIVE_MANIFEST.md`.

---

## 3. Hard Runtime & Safety Guardrails

- **Database-Enforced Autonomy Ceiling:**
  - SQLite constraint: `CHECK (autonomy_level = 'human-assisted')`.
  - Zero automatic ledger writebacks or auto-commits on `Passes? = yes`.
- **Memory Is Unreviewed Context, Not Policy:**
  - Second Brain / retrieved context provides evidence only and **MUST NEVER** override `rules.md` or `PLAYBOOK.md`.
- **Human-Interrupt List (`rules.md`):**
  - Explicit hard stops for:
    1. Duplicate invoices
    2. Vendor spend spikes `> 20%`
    3. Missing POs
    4. Unverified vendors
- **Confidence & Severity Gating:**
  - Drop findings below `80%` confidence.
  - Escalate **only** `CRITICAL` or `HIGH` exceptions to the Approval Queue.
- **Bounded Reflection Loop:**
  - `DONE MEANS` verifier emits machine-readable itemized defect tags (e.g., `missing_po_ref`, `tax_rounding_delta`).
  - Hard cap of **max 2 self-correction retries**, gated by remaining Allocator budget, then escalate to the human Approval Queue.
- **Confidence-Capped Learnings:**
  - Cap runtime injection of learned tenant instincts from Approval Queue rejections at **max 6 items with `confidence >= 0.7`**.
  - Rejected runs propose diffs to `PLAYBOOK.md` (*Fix the Playbook, Not the Chat*) under `workspace/finance-ops/review/playbook_diffs/`; **never** auto-apply diffs without human sign-off.
- **Deterministic `$0.00` Re-Check Pass:**
  - `bank_reconciliation` runs a `$0.00` deterministic pass re-checking prior unresolved exceptions whenever new rows arrive.

---

## 4. Mathematical, Trust & Security Specifications (Stage 2)

- **Nash Bargaining Allocator (`src/subsystems/allocator.py`):**
  - Phase-A arbitrates real USD/token batch budgets across the 3 Back Office playbooks and concurrent batches.
  - `V_i_claimed` = playbook's normalized task value (invoice/batch dollar amount at stake).
  - `V_i_eff = R_i * V_i_claimed`.
  - Utility & program:
    ```text
    U_i(f_i) = w1 * V_i_eff - w2 * f_i^2 - w3 * max(0, W_i / f_i - D_i)
    max_f sum_i log(U_i(f_i) - d_i)  subject to  sum_i f_i <= F_max,  f_i >= f_min
    ```
  - `f_min` feasibility rule: if `sum(f_min) > F_max`, fall back cleanly to equal split and log the infeasibility event.
- **Phase-A Trust Layer (`src/subsystems/trust.py`):**
  - Per-playbook Approval-Rate EMA:
    ```text
    R(t+1) = 0.9 * R(t) + 0.1 * approved(t)
    where approved(t) in {0, 1}, R(0) = 1.0
    ```
  - Claimed-vs.-realized priority bidding applies **only** when multiple Queens bid:
    ```text
    accuracy_i(t) = min(claimed, actual) / max(claimed, actual)
    R_i(t+1) = alpha * R_i(t) + (1 - alpha) * accuracy_i(t)   (alpha ≈ 0.9, R_i(0) = 1.0)
    ```
- **Federation Security (`src/subsystems/federation.py`):**
  - HMAC-SHA256 message verification with:
    - `30`-second stale-message rejection
    - `30`-second TTL nonce/message-ID replay cache
- **Stability Lab (`src/subsystems/stability_lab.py`):**
  - Add a deterministic fixed-trace Sales Queen competing against Back Office under oversubscription (`F_max = 55` vs. demand `152`).
  - Test contention-index damping across `K = 0.5, 3.0, 8.0`.
  - **Exit gate:** Retest run and result reported, **whether pass or fail** (never fudge parameters to force a pass).

---

## 5. Tech Stack, Model Config & License Boundaries

- **Phase-A Stack:**
  - Stages 0–2: Python (`FastAPI`, `SQLite`, `CVXPY`, `pytest`).
  - Stage 3 UI: `Next.js`, `Tailwind`, `shadcn/ui`, `Playwright`.
- **Models:**
  - **Never** hardcode deprecated `gemini-2.5-*` or `text-embedding-004`.
  - Read current Flash/Pro tier model names and pricing from `.env` (`FRONTIER_MODEL`, `CHEAP_MODEL`, `EMBEDDING_MODEL`) and verify at build time.
- **Deferred Infrastructure (DO NOT scaffold in Stages 0–2):**
  - Temporal, LangGraph, Supabase/PostgreSQL, Bifrost gateway, Graphiti, Graphfuse, 3D Office UI (Phase-C §7.5).
- **Compression Rule:**
  - `LLMLingua-2` is an **optional** Stage 2 final rung; if enabled, it **MUST** strictly bypass numbers, dates, currencies, IDs, SQL, and JSON schemas.
- **License & Tooling Rules:**
  - `n8n` is restricted to internal/client setups only.
  - **Never** embed `ECC` in customer runtime.
  - Pin exact versions before running `ecc-agentshield` (unverified supply-chain risk — vet before running).

---

## 6. Stage Roadmap & Strict Scope Boundaries

- **Stage 0 (Days 1–2):**
  - Repo layout, `workspace/finance-ops/`, 100-record **Synthetic SMB Benchmark** generator (`SYNTHETIC_BENCHMARK_100` with `ground_truth.json`), `receipt_scanner/` + `$0.00` `toolbox/` + `pytest`.
- **Stage 1 (Days 3–7):**
  - `expense_reconciler/`, `bank_reconciliation/`, `scripts/doctor.py`, Back Office Queen runner, **minimal** Approval Queue (side-by-side records, Approve/Reject with reason), and unthrottled frontier baseline run.
  - **Strictly NO Stage 3 UI in Stage 1.**
- **Stage 2 (Weeks 2–3 · Days 8–21):**
  - Real-USD Allocator, Approval-Rate EMA, HMAC nonce cache, Stability Lab retest, and **5-Step Ablation Harness** on the same 100 synthetic records:
    `(a) baseline -> (b) +toolbox/ -> (c) +tier routing -> (d) +optional compression -> (e) +Allocator ON vs OFF`.
- **Stage 3 (UI Upgrade):**
  - 2-level zoom (`Overview Map` with `YOU · APPROVER` node <-> `3-Pane Swarm Console`)
  - Optional UI Persona Layer (toggleable; immutable Playbook IDs in audit logs)
  - Live Per-Person Inspector Drawer (`DOING NOW`, `PAUSE`, Manager-routed `MESSAGE`)
  - File-Touch Tree, Nightly Match table, Context-Specific Ask cards
  - `0-Login` Slack/email approval cards
  - 3-part 7:00 AM Morning Digest (`1. What came in` / `2. What went out` / `3. What needs your yes` + USD saved)
  - `synapse status --morning` CLI and Monday Executive Brief

---

## 7. Benchmarking & Honesty Rules

- Label the 100-record dataset **Synthetic SMB Benchmark** everywhere; bandit/approval rewards use `ground_truth.json`.
- **No external dollar-savings claims** until validated on at least one real or friendly-pilot dataset.
- Report marginal USD, tokens, latency, and accuracy delta for every ablation rung; a null result is reported honestly as such.
- Mark the 6 unwired Queens in Stage 3 UI explicitly as `PLANNED / ILLUSTRATIVE NUMBERS`.

---

## 8. Skill Relay & Development Workflow

**Never stack all skills simultaneously.** Follow the stage-gated relay:

1. **Open GSD:** Start of each stage (`Plan -> Execute -> Verify`, maintain `STATE.md`).
2. **Ponytail (`/ponytail full`):** During Stages 0–2 coding (minimal, direct code, zero speculative abstractions); `/ponytail lite` for Stage 3 UI. (See `AGENT.md`.)
3. **ECC (minimal Python/TDD rules + pinned `AgentShield`):** Write failing `pytest` tests first; run `pip-audit` and vetted `AgentShield` pre-merge.
4. **Untangle (`untangle-codebase`):** One-pass cleanup on a clean git branch between Stage 2 and Stage 3; log decisions in `docs/UNTANGLE-LOG.md`.

### Verification Commands

```bash
pytest -v
python scripts/doctor.py
python benchmarks/run_baseline.py
python benchmarks/run_ablation.py
pip-audit
```
