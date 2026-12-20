# SynapseOS: The AI Workforce Operating System

**Master Technical Specification & Commercial Blueprint — Version 4.3 (Final Audited Baseline)**

*Unified Architecture, Playbook & Toolbox Execution Model, End-to-End Runtime Workflow, Tooling & License Audit, First-Class Subsystem Mathematics, Stage 0–3 Solo Build Flow, and Complete 7-Queen / 96-Playbook Catalog*

**Scope:** 7 Department Queens · 96 Modular Playbook Packages · 5 First-Class Subsystems

**Status:** Audited Build & Research Specification (`REAL` / `PARTIAL` / `PHASE-A` / `PLANNED` / `DEFERRED`)

## 1. Executive Summary & Product Identity

SynapseOS is an **AI Workforce Operating System** that transforms autonomous multi-agent execution from an opaque developer script into a visual, governable enterprise org chart. Built around a force-directed visual map of **7 department Queens** (Sales, Deals, Marketing, Operations, Intelligence, Customer, and Back Office) executing **96 modular worker Playbook Packages** (`PLAYBOOK.md` + deterministic `toolbox/` scripts + `DONE MEANS` proof checklists) over a shared **Second Brain**, SynapseOS draws structural inspiration from Ruflo and alassafi.ai's 7-department model while removing artificial node fragmentation and adding a mathematically grounded control plane.

Two core architectural decisions define **Version 4.3**: first, **the product identity is the AI Workforce OS itself** (visual command map, 7 Queens, shared Second Brain, and 96 playbook-driven roles), with the game-theoretic **Allocator**, **Trust Layer**, **Federation**, **Tuner**, and **Stability Lab** engineered as **five first-class subsystems inside the OS**. Second, rather than wiring 96 fragile, long-lived standalone agents, each department runs **one isolated Queen** that loads versioned Playbook Packages in fresh-context runs—combining the simplicity of skill-based AI delegation with strict departmental permission boundaries and budget arbitration.

> **First Customer Story & Commercial Wedge**
>
> General agent orchestration is crowded and heavily funded. SynapseOS leads commercially with **one focused first customer story**: **Back Office Finance-Ops Reconciliation**—clean-room receipt capture, expense matching, and bank reconciliation sitting atop customers' existing ledgers with mandatory human sign-off. The built-in **Allocator, Trust Layer, and prompt-compression pipeline serve as the verifiable proof point**—demonstrating measurable savings per reconciled workload compared to an unthrottled baseline rather than competing as a separate generic pitch.

### 1.1 Core Market Problems Addressed

| Problem Domain | Observed Failure Mode | SynapseOS v4.3 Architectural Resolution |
| :--- | :--- | :--- |
| **Automation Paralysis** | Founders do not know which jobs AI can safely execute today versus which prerequisites are missing. | Visual 7-Queen / 96-worker Map paired with a deterministic Audit Engine (trust floor) and planned GraphSAGE GNN priority ranking. |
| **Runaway Token & API Spend** | Multi-turn context resends, fan-out loops, and static frontier-model calls silently multiply operating costs. | Deterministic `$0`-token `toolbox/` scripts + Nash Bargaining Allocator mapped to dollar/token budgets + optional LLMLingua-2 prose compression + gateway caps + Thompson-sampling bandit routing. |
| **Context Rot & Memory Drift** | Long agent chat histories degrade reasoning accuracy and lose track of changing business facts over time. | Open GSD fresh-context worker spawning, canonical `STATE.md` snapshots, and planned Graphiti temporal entity graphs inside the Second Brain. |
| **Multi-Agent Instability** | Unbounded priority competition causes worker starvation, high-gain feedback oscillation, and dishonest resource claims. | Minimum allocation floors (when feasible under capacity), EMA reputation discounting, and Stability Lab stress testing (structural oversubscription and high-gain oscillation **identified; contention-index fix under evaluation**). |
| **Unchecked External Actions** | Buyers refuse to grant autonomous write access to financial ledgers, CRMs, or client email without strict accountability. | Enforced Autonomy Ladder, database-enforced Back Office `human-assisted` ceiling, Queen consensus reasoning, and mandatory human Approval Queue. |

### 1.2 Target Personas & Operational Success Metrics

SynapseOS serves three core personas: **Dana** (founder/operator of a 3–15 person service business seeking measurable weekly automation without managing infrastructure), **Marcus** (AI implementation agency owner using the Audit Engine and visual Map as a client diagnostic and delivery artifact), and **Priya** (operations or finance lead at a 50–200 person company requiring RBAC, approval queues, budget caps, and immutable audit trails).

| Product & Commercial Metric | Target & Current Verification Boundary |
| :--- | :--- |
| Median time from signup to first completed grounded agent run | $< 15$ minutes (target) |
| **First synthetic benchmark (100 generated records)** | Marginal USD, token, and accuracy results measured on a 100-record synthetic Finance-Ops reconciliation workload vs. an unthrottled baseline (pending Phase-A run). **Dollar claims are not made externally until validated on one real or pilot dataset. Bandit reward in the benchmark uses ground-truth labels.** |
| Human-assisted output approval rate without manual rewrites | $> 70\%$ (target) |
| Blended cost per run after 30 days of Allocator + Bandit + Compression | $\ge 30\%$ lower than Day-1 static baseline (target) |
| Starvation floor & oversubscription behavior | Floor $f_{\min}$ guarantees a minimum share **only when** $\sum f_{\min} \le F_{\max}$; under structural oversubscription the constrained problem is infeasible and the solver falls back to equal split. Contention-index damping is under evaluation. |
| Monthly net tenant churn | $< 5\%$ (target) |

## 2. Complete End-to-End Runtime Workflow

A decisive improvement in Version 4.3 is separating **build-time engineering tools** from **production runtime infrastructure**, and eliminating split-brain orchestration caused by stacking overlapping agent frameworks. The target 6-stage architecture below defines the full system flow; Phase-A ships a lean vertical slice of this pipeline first (see §7.3).

```
Stage 1: Deterministic Event & Webhook Ingestion
         (Native Webhooks / Activities; n8n internal or client-hosted only)
         │  Zero LLM tokens spent on routing, payload parsing, retries, or scheduling
         ▼
Stage 2: Company Control Plane & Durable Orchestration
         (Phase-A: Back Office Queen + Minimal Approval Queue · Later: LangGraph + Temporal + Paperclip Patterns)
         │  Org chart, goal ancestry, atomic task checkout, GSD 5-stage manager loop:
         │  Discuss → Plan → Execute (parallel waves, fresh-context workers) → Verify → Ship
         ▼
Stage 3: Proprietary Cost, Priority & Compression Middleware  [COST-SAVINGS PROOF POINT]
         (SynapseOS Allocator + Trust Layer → Optional LLMLingua-2 Middleware → Gateway Caps)
         │  1. Phase-A Trust: approval-rate EMA per playbook; multi-Queen bid discounting in Phase-C
         │  2. Allocator enforces dollar/token/latency cap + feasible floor + bandit model tier
         │  3. Optional LLMLingua-2 compresses prose context (strictly bypassing JSON, SQL, numbers, IDs)
         │  4. Gateway (Bifrost) enforces virtual key hard caps, cache, failover, MCP auth
         ▼
Stage 4: Shared Second Brain & Grounded Worker Execution
         (Phase-A: Structured Ledger Context + GSD STATE.md · Later: Graphiti + Ruflo HNSW + Reranker)
         │  Fresh-context worker reads minimal state slice + grounded evidence; executes scoped tools
         ▼
Stage 5: Verification, Consensus, Anomaly Check & Human Approval Gate
         (Verify-Before-Commit + Queen Consensus + Human Approval Queue; Autoencoder in Later phase)
         │  Queen posts consensus_notes; human approves/rejects every Finance-Ops action
         ▼
Stage 6: Observability, Cost Receipts & Idempotent Writeback
         (Langfuse-Style Cost Receipts + Idempotent Ledger Writeback · Later: OpenFeature/flagd)
            Updates EMA Reputation, Bandit Beta counts, and systems of record
```

### 2.1 Stage-by-Stage Runtime Mechanics

1. **Deterministic Ingestion (Zero-Token Perimeter):** Inbound CRM updates, Stripe events, bank feeds, receipts, support tickets, and emails enter via signed webhook handlers. Payload normalization, deduplication, and deterministic routing never invoke an LLM. Where clients self-host internal automations, `n8n` may feed webhooks into SynapseOS, but multi-tenant SaaS deployments rely on native activities and connectors to preserve commercial license cleanliness.
2. **Control Plane & Playbook Manager Loop:** Actionable goals become persistent, goal-linked tickets with atomic task checkout so two runs never double-claim a job. Each Queen loads the relevant `PLAYBOOK.md` and executes Open GSD's 5-stage manager loop: capture constraints (*Discuss*), verify the plan fits within the Allocator's budget (*Plan*), dispatch fresh-context worker runs invoking signed-off `toolbox/` scripts first (*Execute*), run the deterministic `DONE MEANS` checklist (*Verify*), and gate external side effects (*Ship*). Full LangGraph + Temporal orchestration scales this loop beyond Phase-A.
3. **Proprietary Cost, Priority & Compression Middleware:** Every LLM call passes through SynapseOS middleware before reaching the model provider. First, deterministic `toolbox/` scripts handle exact logic at **\$0 LLM tokens**. For tasks requiring reasoning, the Allocator arbitrates budget shares: **in Phase-A the Allocator arbitrates the batch budget across the three playbooks and across concurrent batches. A second simulated Queen load (a replayed Sales trace) is added in the Stability Lab to test inter-Queen contention.** The middleware applies EMA reputation discounting and (when enabled) queries the Thompson-sampling bandit to pick the cheapest viable model tier (`cheap`, `standard`, or `frontier`). Optionally, **LLMLingua-2** compresses long retrieved prose and multi-turn histories (project-reported 2x–5x token reduction and 1.6x–2.9x latency speedup; to be benchmarked directly on SynapseOS workloads). Strict deterministic guardrails apply `force_tokens` and completely bypass compression on JSON tool schemas, SQL/API payloads, dates, invoice numbers, and financial figures so exact business data is never corrupted. In the full stack, **Bifrost** enforces hard per-Queen virtual key budgets, semantic caching, provider failover, and MCP tool routing.
4. **Shared Second Brain & Retrieval Pipeline:** The Second Brain combines three complementary memory layers: **Graphiti** (tracking temporal validity of changing facts such as updated vendor rates or canceled contracts), an **HNSW vector + hybrid graph store** (`pgvector` HNSW informed by Ruflo's `agentdb` and `rag-memory` patterns), and **GSD canonical state files** (`STATE.md`, `CONTEXT.md`, `company.md`, `offer.md`, `voice.md`, `rules.md`) alongside each Queen's versioned `PLAYBOOK.md` library. Bi-encoder retrieval fetches the top-20 chunks using the **current Gemini embedding model (verify name and dimensions at build time)**, and an open-source cross-encoder (`cross-encoder/ms-marco-MiniLM-L-6-v2`) reranks them to the top-5 grounded passages.
5. **Verification, Proof Gate, Consensus & Approval Queue:** Before any output modifies the Second Brain or triggers an external SaaS write, four checks run in sequence: (a) the Playbook's deterministic **`DONE MEANS` Proof Checklist** (with bounded 1–2 retry reflection using machine-readable defect tags such as `missing_po_ref` or `tax_rounding_delta` gated by remaining budget), (b) a GSD verify-before-commit schema check, (c) a planned undercomplete autoencoder anomaly check, and (d) a cheap-tier Queen consensus review. For `human-assisted` roles (and unconditionally for every Back Office task), execution pauses until a human sends an approval or rejection from the Approval Queue.
6. **Playbook Patching, Observability & Feedback Loops:** Runtime policies—starvation floors, gain damping caps, LLMLingua compression rates, shadow/dry-run mode, and emergency kill-switches—are controlled per tenant without redeployment via **OpenFeature + `flagd`** (Later phase). **Langfuse-style receipts** capture trace spans, exact token deltas, toolbox savings, and human approval outcomes. Every approval or rejection updates the Playbook's EMA reputation score, the bandit's Beta posterior, and—on rejection—proposes a versioned diff to `PLAYBOOK.md` (**"Fix the Playbook, Not the Chat"**).

### 2.2 Onboarding, Interview-to-Playbook Ingestion & Agency Audit Workflows

**Tenant Onboarding & The Interview (Target $< 15$ Minutes):** New users complete a 5-minute guided Onboarding Interview that produces two linked artifacts: (1) structured Second Brain documents (`company.md`, `offer.md`, `voice.md`, `rules.md`) and (2) executable job playbooks (`PLAYBOOK.md` containing `GOAL`, `STEPS`, `RULES`, and `DONE MEANS`) generated by quizzing the operator until the Queen can take over the task. Users supplement this anytime via the persistent Knowledge Dropzone (PDF/DOCX/plain text). Ingestion splits documents into ~500-token sliding windows (15% overlap), embeds chunks, runs the deterministic Audit Engine to mark all 96 nodes `ready` or `blocked`, and renders the live visual Map.

**Agency White-Label Audit Flow:** Implementation agencies spin up an isolated Client Workspace, ingest prospect documentation, run deterministic readiness scoring (plus global-prior or GNN priority ranking), and export a branded PDF roadmap showing exactly which of the 96 roles are ready today and which prerequisites unlock the highest-ROI workflows first.

### 2.3 Playbook & Toolbox Architecture (Adapted AI Delegation Pattern)

To avoid the reliability collapse of wiring dozens of half-finished standalone agents together, SynapseOS adapts the four-part **AI Delegation / Playbook Pattern** directly into its 7-Queen runtime:

| Delegation Step | Adapted Mechanics Inside SynapseOS | Operational & Cost Impact |
| :--- | :--- | :--- |
| **1. The Interview → `PLAYBOOK.md`** | Guided Q&A quizzes the founder/controller on inputs, edge cases, approval rules, and output format, compiling answers into a structured `PLAYBOOK.md` file (`GOAL`, `STEPS`, `RULES`, `DONE MEANS`). | Replaces ad-hoc prompting with versioned, tenant-specific SOPs that survive session resets and prevent context rot. |
| **2. The Toolbox (`toolbox/`)** | Every approved script, Pydantic schema, CSV normalizer, and report template is saved in a versioned `toolbox/` folder and bound to `PLAYBOOK.md` as a mandatory rule. | Powers the Phase-A cost wedge: once a script is signed off, the Queen executes it deterministically for **\$0 LLM tokens** instead of regenerating logic every run. |
| **3. The Proof (`DONE MEANS`)** | An explicit verification checklist embedded in `PLAYBOOK.md` (e.g., "every flagged discrepancy links both source IDs; totals sum to cent precision; Pydantic schema passes") runs before human handoff, with at most 1–2 bounded retries on itemized defect tags. | Catches formatting errors, missing citations, and math mismatches automatically before wasting the human reviewer's time in the Approval Queue. |
| **4. Fix the Playbook, Not the Chat** | When a human clicks **Reject (with reason)** in the Approval Queue, SynapseOS does not patch a throwaway chat thread; it logs an EMA reputation penalty and drafts a versioned diff to `PLAYBOOK.md` for human sign-off. | Creates a compounding operational moat: every human correction permanently upgrades the Playbook for all future runs. |

**Why 7 Isolated Queens + 96 Playbooks Beats "One Agent for Everything":** Running a single global agent across 96 business jobs breaks down in B2B production for four reasons: (1) flat skill libraries without departmental routing create tool/prompt crowding and selection ambiguity at scale; (2) hard compliance boundaries prevent an autonomous Marketing scraper from sharing tool credentials or execution scope with a Back Office Finance role hard-capped at `human-assisted`; (3) parallel waves and heterogeneous model tiers (cheap Flash vs. frontier Pro) require isolated contexts; and (4) cross-department spend contention still requires the **Nash Bargaining Allocator** and **EMA Trust Layer** to arbitrate real USD budgets fairly.

```
Phase-A Back Office Queen (Admin Controller) — Playbook & Toolbox Layout:
playbooks/back_office/
├── receipt_scanner/
│   ├── PLAYBOOK.md            # GOAL, STEPS, RULES, DONE MEANS (zero-hallucination schema check)
│   └── toolbox/
│       ├── ocr_extract.py     # Deterministic OCR / PDF text extraction ($0 LLM tokens)
│       └── receipt_schema.py  # Strict Pydantic validation (vendor, date, total, invoice_id)
├── expense_reconciler/
│   ├── PLAYBOOK.md            # Exact-match-first rule; escalate only fuzzy/ambiguous rows
│   └── toolbox/
│       └── exact_matcher.py   # Pure Python exact amount/date/ID matcher ($0 LLM tokens)
└── bank_reconciliation/
    ├── PLAYBOOK.md            # Exception-only brief; attach both conflicting source records
    └── toolbox/
        ├── csv_normalizer.py  # Bank & Stripe feed normalization ($0 LLM tokens)
        └── exception_tmpl.md  # Side-by-side audit template for the Approval Queue

Folder-as-Handoff-Contract (One Workspace · Start to Approval):
workspace/finance-ops/
├── company/                   # vendor_rules.md, rules.md (interrupt list), chart_of_accounts.md, STATE.md
├── inputs/                    # Raw uploaded receipts, bank CSVs, Stripe feeds
├── parsed/                    # Validated Pydantic JSON outputs from Receipt Scanner
├── reconciled/                # Deterministic $0-token exact matches (with source IDs)
├── exceptions/                # Mismatches & Cost Leak flags awaiting human review
└── review/checklist.md        # Visible DONE MEANS verification log gating Approval Queue
```

**Folder-as-Handoff-Contract:** Rather than passing bloated multi-turn JSON blobs through chat memory between steps, every Playbook reads from and writes to explicit, inspectable artifacts inside one workspace directory (`inputs/ → parsed/ → reconciled/ → exceptions/ → review/checklist.md`). This reinforces Open GSD's anti-context-rot discipline and produces an audit-ready paper trail automatically.

**Playbook Runtime Guardrails:** Four lightweight operational boundaries keep Playbook execution predictable as tenant rules grow: (1) **Confidence-Capped Learnings**—runtime injection of tenant-specific patterns learned from Approval Queue rejections is capped at **max 6 items with confidence $\ge 0.7$** to prevent prompt bloat; (2) **Memory Is Unreviewed Context, Not Policy**—Second Brain retrievals (emails, notes, Graphiti facts) supply evidence only and never override explicit opt-in rules in `rules.md` or `PLAYBOOK.md`; (3) **Confidence Filtering ($\ge 80\%$) & Severity Gating**—`DONE MEANS` verifiers and the Cost Leak Finder deduplicate findings, drop $< 80\%$ confidence noise, and escalate only `CRITICAL` or `HIGH` issues; and (4) **Manifest-Driven `doctor` / `repair` Checks**—each Queen tracks its `PLAYBOOK.md` and `toolbox/` files in a lightweight manifest so integrity checks validate edits safely without touching unrelated files.

## 3. Complete Tooling, Extracted Primitives & License Audit

Every tool in the **Version 4.3** architecture has been classified by execution phase (Runtime vs. Build-Time vs. Research-Only) and audited for commercial SaaS licensing compatibility. Proprietary reverse-engineering and fair-code embedding traps are explicitly excluded from shipped multi-tenant code.

### 3.1 Master Technology Stack & License Matrix

| Layer | Tool / Component | License / Catch | Scope | Exact Role & Architectural Decision |
| :--- | :--- | :--- | :--- | :--- |
| **Core IP Wedge** | SynapseOS Allocator, Trust Layer, Tuner & Stability Lab | Proprietary / Project Core | Runtime | Nash Bargaining budget control, EMA reputation discounting, GA+GWO Pareto tuning, starvation/stability enforcement. |
| **Agent Graphs** | LangGraph | Permissive OSS (MIT) | Runtime (Later) | Stateful Queen/worker execution graphs, parallel wave branching, GSD verify-before-commit loops, and checkpointing. |
| **Durable Workflows** | Temporal (self-hosted) | Apache 2.0 | Runtime (Later) | Multi-day human approval pauses (0 compute), idempotent financial retries, cron triggers, and child-workflow fan-out. |
| **Company Org Plane** | Paperclip (`paperclipai/paperclip`) | MIT | Runtime / Patterns | Org-chart hierarchy, atomic task checkout locks, goal ancestry, heartbeat scheduling, and rollback governance patterns. |
| **LLM + MCP Gateway** | Bifrost (`maximhq/bifrost`) | Apache 2.0 core (Enterprise tier for advanced MCP governance/RBAC/clustering) | Runtime (Phase-A Proxy / Later Full) | Go-based gateway (project-reported $< 200\,\mu\text{s}$ overhead at 5k RPS): drop-in multi-provider routing, virtual keys, hard spend caps, semantic cache, failover, OTel, and basic MCP routing in OSS core. |
| **LLM Gateway (Alt)** | LiteLLM | MIT core + proprietary `enterprise/` | Backup Only | Avoided as primary gateway due to Python high-concurrency latency and blurred `enterprise/LICENSE` admin boundaries. |
| **Prompt Compression** | LLMLingua-2 (Microsoft Research) | MIT | Runtime (Optional in Phase-A) | Fast task-agnostic prose compression (project-reported 2x–5x reduction; unverified on SynapseOS finance runs yet); strictly bypassed on JSON schemas, SQL, and financial numbers. |
| **LLM & Embeddings** | Groq OpenAI-compatible API (Phase-A); local-only / deferred embeddings | Metered API | Runtime | **Baseline = largest Groq model (`FRONTIER_MODEL`), tier = `CHEAP_MODEL`, prices from `.env`**; embeddings removed from Phase-A. |
| **Temporal Memory** | Graphiti (Zep) | Permissive OSS | Runtime (Later) | Real-time temporal knowledge graph tracking entity validity windows and superseded business facts inside the Second Brain. |
| **Database & Auth** | Supabase Self-Hosted (Postgres 16 + pgvector) | Apache 2.0 / PostgreSQL | Runtime (Later) | Multi-tenant relational store with strict RLS, GoTrue auth, Storage, and HNSW vector indexing. (Phase-A uses SQLite.) |
| **Cache & Realtime** | Redis 7 | OSS / Dual | Runtime (Later) | Sliding-window rate limits, hot Second Brain query cache, and `tenant:<id>:agent_runs` pub/sub relay to browser WebSockets. |
| **Feature Flags** | OpenFeature + `flagd` (or Unleash / Flagsmith) | Apache 2.0 / OSS core | Runtime (Later) | Live per-tenant Allocator parameters, LLMLingua compression rates, shadow/enforce toggles, and emergency agent kill-switches. |
| **Observability & Evals** | Langfuse + OpenTelemetry / LGTM (MLflow alt) | MIT core + `/ee` (MLflow Apache 2.0) | Runtime | Trace-level cost-per-run, compression quality evals, prompt/skill versioning, and verifiable savings receipts for customers. |
| **ML / DL Service** | Python 3.12 + FastAPI + PyTorch Geometric + CVXPY | BSD / Apache / MIT | Runtime | Serves Nash Bargaining solver (ECOS/SCS), GraphSAGE GNN, Thompson bandit, autoencoder anomaly check, cross-encoder reranker, and GA+GWO tuner. |
| **Frontend & Map** | Next.js 15, React 19, Tailwind v4, shadcn/ui, `react-force-graph-2d` | MIT | Runtime | 60fps Canvas force-directed Map (100+ nodes), Swarm Console, slide-over Detail Panel, Approval Queue, and Recharts dashboards. |
| **Workflow Glue** | n8n | Fair-Code (Sustainable Use License) | Internal / Client-Hosted Only | **License Warning:** Do not embed inside multi-tenant commercial SaaS without a commercial embed license. Use Temporal/MCP natively in SaaS. |
| **Dev Discipline** | Ponytail (`SKILL.md` / `AGENTS.md`) | OSS Skill | Build-Time Only | Prevents coding agents from over-engineering SynapseOS during development (project-reported $-53\%$ code, $-45\%$ dev tokens); never placed in customer runtime. |
| **Agent Security & Rules** | ECC (`affaan-m/ECC`) & `ecc-agentshield` | MIT | Build-Time Only | **Unverified; vet before running.** Optional standalone scan for prompts, MCP configs, hooks, secrets, and lockfiles. Never install the full 300+ skill pack, stack blindly on Ponytail + Open GSD, or embed in customer runtime. |
| **Spec Engineering** | Open GSD (`open-gsd/gsd-core`) | MIT | Build-Time + Extracted Patterns | Enforces spec-driven dev milestones; its anti-context-rot manager patterns and optional `gsd-graph` are extracted into Queens & Second Brain. |
| **Swarm Primitives** | Ruflo (`ruvnet/ruflo`) | MIT | Extracted Primitives | Avoid stacking full Ruflo alongside Paperclip/LangGraph; selectively harvest memory, federation, security, and harness modules. |
| **Analysis & Domain Ref** | REA (`morluto/rea`) & Rillet ERP Concepts | Research / Clean-Room Only | Never Shipped | Never copy proprietary code or reverse-engineer an unaudited ERP. Extract public Finance-Ops workflow requirements clean-room and integrate with existing ledgers. |

### 3.2 Extracted Primitives Blueprint (Open GSD, Ruflo & Rillet Clean-Room)

| Source Project | Extracted Primitives / Concepts | Exact Placement Inside SynapseOS v4.3 |
| :--- | :--- | :--- |
| **Open GSD** (`gsd-core`, MIT) | Fresh-context worker spawning; canonical `STATE.md` / `CONTEXT.md` files; 5-stage loop (`Discuss → Plan → Execute → Verify → Ship`); parallel waves; verify-before-commit gates; pre-execution security hooks. | Embedded directly inside every Department Queen's execution loop and Second Brain persistence layer to eliminate context rot and block prompt-injection payloads before tool execution. |
| **Ruflo — Memory** (`ruvnet/ruflo`, MIT) | `ruflo-agentdb` (HNSW vector index; project-reported 1.9x–4.7x speedup vs. brute force at 5k–20k items), `ruflo-rag-memory` (hybrid search + graph hops), `ruflo-rvf` (cross-session snapshots), `ruflo-graph-intelligence` (PageRank + delta updates). | Planned integration into the Second Brain retrieval engine alongside Graphiti temporal entities for incremental graph updates without full re-indexing. |
| **Ruflo — Pods & Security** (`ruvnet/ruflo`, MIT) | `ruflo-business-pods` (dry-run tick runner), `ruflo-ai-team` (tenant isolation), `ruflo-loop-workers`, `ruflo-x-gateway` (signed federation), `ruflo-agntcy` (intent-scoped auth), `ruflo-aidefence` (injection/PII block), `ruflo-protector`. | Informs multi-tenant Queen execution, dry-run cost simulations prior to customer billing, signed cross-Queen federation, and runtime watchdog modes (`learn` / `notify` / `enforce`). |
| **Ruflo — Intelligence** (`ruvnet/ruflo`, MIT) | `ruflo-intelligence` (ReasoningBank trajectory learning) and `MetaHarness` (1–100 readiness grading, config security scan, regression snapshots). | Planned to feed historical trajectory outcomes into the Trust Layer and gate prompt/config changes inside the Stability Lab prior to tenant rollout. |
| **Rillet Domain Study** (Clean-Room Only) | Contract-to-cash event pipeline; exception-first zero-day close (project-reported 93%+ auto-matching benchmark); ledger-native drill-down links; unified source-of-truth SaaS metrics (ARR/MRR/burn); API idempotency keys & sandbox isolation. | Defines the Phase-A **Back Office / Finance-Ops Queen** reconciliation workflow sitting on top of clients' existing ledgers (QuickBooks, Xero, NetSuite, or Rillet API) with strict `human-assisted` sign-off. |

## 4. The Five First-Class OS Subsystems & Formal Mathematics

SynapseOS's technical differentiation lies in five interconnected subsystems embedded inside the OS. Each subsystem solves a concrete failure mode exposed by the layer before it, tracked honestly by current implementation state:

| Subsystem | Status | Current Engineering State & Open Verification Items |
| :--- | :--- | :--- |
| **1. Allocator** | **REAL (Toy Units)** | CVXPY Nash Bargaining solver works on virtual CPU units; translating $F_{\max}$ to real USD/tokens and benchmarking on the 100-record synthetic Finance-Ops workload is the primary Phase-A milestone. |
| **2. Trust Layer** | **REAL (EMA) / PLANNED (AE)** | EMA behavioral reputation discounting is implemented; Phase-A uses approval-rate EMA per playbook; autoencoder anomaly detector is planned for a later phase. |
| **3. Federation** | **REAL (HMAC + 30s Nonce Cache)** | HMAC-SHA256 message authentication with a 30-second freshness window and 30-second in-memory nonce replay cache (resets on process restart); ECDSA/asymmetric signing remains planned. |
| **4. Tuner & ML Layer** | **PARTIAL** | Hybrid GA+GWO offline solver with crowding-distance archive tested on toy case; GraphSAGE GNN, Thompson bandit, and Louvain clustering are planned. |
| **5. Stability Lab** | **PARTIAL (Open Issues)** | Stress tests identified oscillation ($K = 0.5, 3.0$) and divergence ($K = 8.0$) under oversubscription ($F_{\max} = 55$ vs. demand $152$); contention-index fix has not been retested yet. |

### 4.1 Subsystem 1: Game-Theoretic Allocator (Nash Bargaining & Commercial Budget Control)

When multiple workloads share constrained compute or API spend, uncoordinated allocation forms a non-cooperative game whose Pure Strategy Nash Equilibrium (PSNE) triggers a tragedy of the commons: aggressive workloads grab maximum capacity while downstream tasks starve and violate deadlines. Rather than patching the non-cooperative game, the SynapseOS Allocator replaces it with a mediated cooperative game solved via the **Nash Bargaining Solution (NBS)**.

**Phase-A Scope:** In Phase-A the Allocator arbitrates the batch budget across the three playbooks and across concurrent batches. A second simulated Queen load (a replayed Sales trace) is added in the Stability Lab to test inter-Queen contention. In Phase-A, $V_i^{\text{claimed}}$ is the playbook's task value (for example, the normalized invoice or batch dollar amount at stake), and $V_i^{\text{eff}} = R_i \cdot V_i^{\text{claimed}}$ where $R_i$ is the playbook's approval-rate EMA.

For each workload $i$ with task value $V_i$, workload $W_i$, deadline $D_i$, allocated rate $f_i$, execution time $T_i = W_i / f_i$, and SLA breach $\text{breach}_i = \max(0, T_i - D_i)$, the concave utility function and convex optimization program are:

$$
U_i(f_i) = w_1 \cdot V_i^{\text{eff}} - w_2 \cdot f_i^2 - w_3 \cdot \max\!\left(0, \frac{W_i}{f_i} - D_i\right)
$$

$$
\max_{f} \sum_i \log\big(U_i(f_i) - d_i\big) \quad \text{subject to} \quad \sum_i f_i \le F_{\max}, \quad f_i \ge f_{\min} \; \forall i \quad \left[\text{requires } \sum f_{\min} \le F_{\max}\right]
$$

**Mathematical Validity & Feasibility Boundary:** The quadratic cost penalty $-w_2 \cdot f_i^2$ reflects standard Dynamic Voltage and Frequency Scaling (DVFS) power economics while remaining strictly concave. Because $W_i / f_i$ is convex for $f_i > 0$, $\max(0, W_i / f_i - D_i)$ is convex and its negation is concave. Thus $U_i(f_i)$ is concave and CVXPY (ECOS/SCS) solves the global optimum in milliseconds whenever feasible. Crucially, the floor constraint $f_i \ge f_{\min}$ guarantees a minimum share **only when** $\sum f_{\min} \le F_{\max}$; under structural oversubscription where total floor demand exceeds capacity, the constrained program is infeasible and the solver falls back to equal split.

**3-Queen Toy Case (Virtual CPU Units — Illustrative Solver Test, Not Dollar Savings):** Evaluated on three synthetic Queens under virtual capacity $F_{\max} = 25$, weights $w_1 = 1, w_2 = 0.01, w_3 = 2$, and floor $f_{\min} = 1.0$ (Sales: $V=10, W=40, D=1.0\text{s}$; Marketing: $V=6, W=30, D=1.5\text{s}$; Intelligence: $V=4, W=20, D=2.0\text{s}$):

| Allocation Method | Sales $f_i (U_i)$ | Marketing $f_i (U_i)$ | Intelligence $f_i (U_i)$ | Total Utility |
| :--- | :--- | :--- | :--- | :--- |
| **Nash Bargaining (NBS)** | $8.94\ (+2.25)$ | $9.01\ (+1.53)$ | $7.04\ (+1.83)$ | $+5.61$ |
| Equal Split Baseline | $8.33\ (+1.71)$ | $8.33\ (+1.11)$ | $8.33\ (+2.51)$ | $+5.32$ |
| First-Come-First-Served | $15.87\ (+4.44)$ | $9.13\ (+1.59)$ | $1.00\ (\mathbf{-32.01})$ | $-25.98$ |

**Honest Interpretation & Next Benchmark:** Against Equal Split ($+5.32$), NBS ($+5.61$) delivers only a modest **~5% utility gain** on this toy case. The meaningful operational win demonstrated here is **preventing catastrophic FCFS starvation**, where Intelligence collapses to $-32.01$ and drags total system utility to $-25.98$. Because this benchmark uses virtual CPU units, it does **not** constitute verified financial savings. In Phase-A, $F_{\max}$ and $W_i$ are translated into actual USD spend, token counts, and wall-clock latency on the 100-record synthetic Finance-Ops benchmark, with ablation separating each cost-saving component.

### 4.2 Subsystem 2: Trust Layer (Message Authentication, EMA Reputation & Planned Anomaly Detection)

Nash Bargaining relies on honest priority signals. Message authentication prevents external forgery and tampering in transit, but **signing does not prevent an agent from honestly signing an inflated bid**. SynapseOS therefore separates transport integrity from behavioral honesty:

* **Authenticated Federation Envelopes (`REAL`):** Every direct inter-Queen `FederationRequest` and `0-Login` approval webhook is authenticated using **HMAC-SHA256** with a **30-second freshness window** and a **30-second in-memory nonce replay cache** (note: the in-memory nonce cache resets on process restart; asymmetric ECDSA signing remains a planned upgrade).
* **EMA Behavioral Reputation Discounting (`REAL`):**
  * **In Phase-A, trust is an approval-rate EMA per playbook:**
    $$
    R(t+1) = 0.9 \cdot R(t) + 0.1 \cdot \text{approved}(t)
    $$
  * **The claimed-versus-realized priority form applies when multiple Queens bid:**
    $$
    \text{accuracy}_i(t) = \frac{\min(\text{claimed}, \text{actual})}{\max(\text{claimed}, \text{actual})}, \qquad R_i(t + 1) = \alpha \cdot R_i(t) + (1 - \alpha) \cdot \text{accuracy}_i(t), \qquad V_i^{\text{eff}} = R_i \cdot V_i^{\text{claimed}}
    $$
    with $R_i(0) = 1.0$ and $\alpha \approx 0.9$.
* **Undercomplete Autoencoder Anomaly Detector (`PLANNED`):** A PyTorch autoencoder ($32 \to 16 \to 8 \to 16 \to 32$) trained on normal run metadata (output length, latency, embedding distance from Second Brain context) is planned for a later phase to flag statistical outliers via reconstruction MSE before they hit the Approval Queue.

### 4.3 Subsystem 3: Federation & Cloud Security Layer

Direct Queen-to-Queen federation (for example, Campaign Director requesting competitive intelligence from Research Nexus mid-swarm) avoids Second Brain bottlenecks while layering explicit trust and isolation controls:

* **HMAC-SHA256 Integrity, Stale-Message & Replay Rejection (`REAL`):** Direct envelopes and `0-Login` webhooks carry an HMAC-SHA256 MAC, a 30-second timestamp check rejecting stale messages, and a 30-second in-memory nonce replay cache (resets on process restart). Asymmetric ECDSA keypairs are tracked as a planned hardening item.
* **Capability & Intent-Scoped Tool Authorization (`PLANNED — Full Stack`):** Adapted from `ruflo-agntcy` and enforced centrally at the MCP Gateway so every worker only accesses its fixed, auditable tool bindings.
* **Prompt Injection & Multi-Tenant Isolation (`PLANNED — Full Stack`):** Pre-execution security hooks (Open GSD + `ruflo-aidefence` patterns) scan inbound payloads, while PostgreSQL Row-Level Security (RLS) isolates tenant tables (verified via `pgTAP` allow/deny suites once multi-tenant Supabase is deployed).

### 4.4 Subsystem 4: Tuner & Neural Intelligence Layer

Static Allocator weights $(w_1, w_2, w_3)$ cannot simultaneously minimize cost, eliminate lateness, and maximize quality. SynapseOS models automated policy tuning and agent intelligence through four components:

1. **Hybrid Genetic Algorithm + Grey Wolf Optimizer (`GA+GWO — PARTIAL / Toy-Tested`):** Combining GA crossover/mutation with Grey Wolf Optimizer alpha/beta/delta leader updates, the offline Tuner searches three conflicting objectives—minimizing cost $C = \sum f_i^2$, minimizing SLA breach $L = \sum \max(0, T_i - D_i)$, and maximizing value-weighted quality $Q = \sum (V_i \times \text{confidence}_i)$. Two empirically caught bugs—leader collapse and archive clustering—were resolved using a persistent non-dominated archive trimmed by **crowding distance**, producing a smooth monotonic Pareto front on the 3-Queen virtual toy case:

| Pareto Front Trade-Off Point (Toy Case) | Total Cost ($C$) | Total Lateness ($L$) | Weighted Quality ($Q$) |
| :--- | :--- | :--- | :--- |
| Low-Cost / Eco End | $18.1$ | $31.7\text{ sec}$ | $2.28$ |
| Balanced Middle | $69.0$ | $14.0\text{ sec}$ | $4.45$ |
| Strict-SLA / High-Quality End | $208.6$ | $6.4\text{ sec}$ | $7.95$ |

2. **GraphSAGE Inductive GNN Priority Ranker (`PLANNED`):** Ranks "which ready agent or Queen to activate next" using node features (description embedding, department, autonomy, activation state) and dependency plus co-activation edges. Inductive GraphSAGE generalizes to newly added workers without full retraining, remains gated behind a cold-start threshold ($\ge 5$ completed runs), and never overrides a deterministic Audit Engine `blocked` status.
3. **Thompson-Sampling Contextual Bandit Router (`PLANNED`):** Models each tenant-agent-tier pair as $\text{Beta}(\text{successes} + 1, \text{failures} + 1)$ over `{cheap, standard, frontier}`. Because human approval (or ground-truth labels in the Phase-A synthetic benchmark)—not mere technical completion—supplies the reward signal, the router is designed to converge on the lowest-cost model tier that consistently passes review.
4. **Louvain Department Clustering (`PLANNED`):** Periodically evaluates cosine-similarity communities across `agent_nodes.description_embedding` to verify whether departments (such as Sales/Deals or Back Office Finance/HR) should merge or split without requiring a schema migration.

### 4.5 Subsystem 5: Stability Lab (Identified Failure Modes — Fix Under Evaluation)

Stability testing has **not yet retired** starvation under structural oversubscription or high-gain feedback instability. Rather than claiming production reliability prematurely, the Stability Lab tracks exact observed failure modes and active engineering remedies:

* **Observed Instability Under Oversubscription (Identified):** In stress testing with capacity $F_{\max} = 55$ against aggregate demand $152$, proportional feedback gains $K = 0.5$ and $K = 3.0$ produced sustained **oscillation**, while $K = 8.0$ **diverged**.
* **Floor Infeasibility Under Structural Oversubscription (Identified):** A minimum floor $f_{\min}$ guarantees a minimum allocation only when $\sum f_{\min} \le F_{\max}$. Under structural oversubscription, the floor constraints become infeasible and the solver drops back to equal split—meaning $f_{\min}$ alone does not cure oversubscription.
* **Contention-Index Damping Fix (Under Evaluation — Not Yet Retested):** A contention-index mechanism and bounded gain cap have been designed to dampen feedback oscillations and handle oversubscribed demand gracefully, but **retesting has not yet been completed**. Production reliability claims remain gated until the contention-index retest is executed and its outcome reported.
* **Regression & Shadow Replay Harness (`PLANNED`):** Combining Ruflo's `MetaHarness` readiness grading with shadow replay traces will gate prompt edits or LLMLingua-2 compression changes prior to customer rollout.

## 5. System Architecture, Data Model & Governance Contracts

### 5.1 Core API & Service Boundary Surface

| Endpoint / Action | Transport | Responsibility & Security Boundary |
| :--- | :--- | :--- |
| `GET /api/agents/catalog` | Route Handler | Returns 7 Queens + 96 workers joined with tenant `user_agents`, deterministic `audit_snapshots`, and GNN `ml_agent_scores` for the Map. |
| `POST /api/agents/user-config` | Route Handler | Saves `custom_instructions` and `autonomy_override`; fast-fails if override exceeds `max_autonomy_level` (enforced again by DB trigger). |
| `POST /api/second-brain/ingest` | Route Handler | Uploads/parses documents and triggers `ingestSecondBrainWorkflow` (chunking, embeddings, Graphiti update, audit rescore). |
| `runAgent` / `runSwarm` | Server Actions | Validates session ownership and launches durable Temporal workflow (`runAgentWorkflow` or `runSwarmWorkflow`). |
| `approveRun` / `rejectRun` | Server Actions | Delivers Temporal `approvalSignal` or `rejectionSignal`; updates EMA reputation, bandit state, and GNN training events. |
| `GET /api/runs/approval-queue` & `/history` | Route Handlers | Lists pending `needs_review` runs (with anomaly & Queen consensus notes) and paginated historical run telemetry. |
| `POST /api/webhooks/stripe` & `/[provider]` | Webhooks | Signature/HMAC-verified Stripe billing events and inbound MCP triggers (Gmail, CRM, Zendesk) mapped strictly by connected-account record. |
| `ml-service: /allocate, /rank, /route, /anomaly-check, /report_outcome` | Internal FastAPI | Service-to-service authenticated endpoints executing CVXPY Nash Bargaining, GraphSAGE ranking, Thompson bandit routing, autoencoder scoring, and EMA reputation updates. |
| `GET /admin/metrics` & `/admin/tenants/:id` | Superadmin Only | Explicit allowlist-gated (`ADMIN_USER_IDS`), fail-closed operator telemetry using ESLint-isolated service-role access (v1.1+ scope). |

### 5.2 Core Database Schema Summary (PostgreSQL 16 + pgvector — Phase-B; SQLite in Phase-A)

| Table | Key Columns & Constraints | Role & Row-Level Security Policy |
| :--- | :--- | :--- |
| `agent_nodes` | `id`, `slug`, `agent_role` (`queen`/`worker`), `parent_agent_id`, `department`, `max_autonomy_level`, `can_request_federation`, `requires_doc_types[]`, `dependencies[]`, `description_embedding` | Shared catalog of 103 nodes (7 Queens + 96 workers). HNSW index on description embeddings. Public read-only via RLS. |
| `user_agents` | `user_id`, `agent_id`, `custom_instructions`, `autonomy_override`, `current_status`, `schedule_cron` | Per-tenant configuration and live state. Trigger `trg_autonomy_ceiling` blocks raising autonomy above `max_autonomy_level`. RLS: `auth.uid() = user_id`. |
| `swarms` & `swarm_federation_requests` | `queen_agent_id`, `goal_text`, `decomposition_plan JSONB`, `status`, `consensus_passed`, `consensus_notes`, `temporal_workflow_id` | Queen-level execution record fanning out into child `agent_runs` plus signed cross-Queen federation requests. Tenant-scoped RLS. |
| `agent_runs` & `agent_run_events` | `user_agent_id`, `swarm_id`, `run_status`, `model_used`, `model_tier_selected`, `cost_usd`, `approved_by`, `rejection_feedback` | Immutable telemetry and step-level audit trail for dashboards, billing metering, and compliance. Tenant-scoped RLS. |
| `second_brain_documents` & `second_brain` | `document_type` (`company`/`offer`/`voice`/`client`), `chunk_index`, `content`, `embedding`, `token_count` | HNSW-indexed tenant knowledge chunks paired with Graphiti temporal entities and GSD `STATE.md` snapshots. Tenant-scoped RLS. |
| `audit_snapshots`, `ml_agent_scores`, `router_bandit_state`, `run_anomaly_flags`, `reputation` | `status` (`ready`/`blocked`), `predicted_priority`, `successes`/`failures`, `anomaly_score`, `reputation_score` | Stores deterministic readiness, GNN rankings, Thompson bandit posteriors, autoencoder flags, and EMA trust scores. Tenant-scoped RLS. |

### 5.3 End-to-End Decision Authority Matrix

| Operational Decision | Authoritative Mechanism | Enforcement Layer |
| :--- | :--- | :--- |
| Catalog definition, MCP tools & trigger eligibility | Catalog Owner (Founder / Product Lead) | `agent_nodes` (not tenant-editable) |
| Whether a tenant can activate a node today | Deterministic Audit Engine (Second Brain + dependencies) | `audit_snapshots` (trust floor) |
| Which ready node to activate next | GraphSAGE GNN ($\ge 5$ runs) or deterministic fallback | `ml_agent_scores` |
| Budget share, token cap & SLA priority | Nash Bargaining Allocator + EMA Reputation | `ml-service /allocate` + Bifrost virtual keys |
| Model tier (`cheap` / `standard` / `frontier`) | Thompson-Sampling Contextual Bandit | `router_bandit_state` + Bifrost |
| Context compression ratio & field bypass | Optional LLMLingua-2 + deterministic schema/numeric guardrails | Middleware + OpenFeature flags |
| Human approval requirement | Worker `autonomy_level` (tenant may only lower) | `trg_autonomy_ceiling` DB trigger |
| Swarm output consistency check | Queen Consensus Activity (advisory signal, never bypass) | `swarms.consensus_notes` |
| Final go/no-go on external actions | Human operator (mandatory for all Back Office tasks) | Temporal `approvalSignal` |

### 5.4 UI/UX Design & Quality Assurance Pyramid

**Interface Architecture (Stage 1 Minimal vs. Stage 3+ Full Command Center):** Built with a restrained mission-control visual system (dark canvas `#0B0D12`, surface `#13161D`, primary accent `#5B8DEF`, Inter UI typography, and JetBrains Mono strictly for logs and prompts).

* **Stage 1 (Minimal Operator UI):** Strictly limited to a minimal **Approval Queue** showing side-by-side conflicting records, `DONE MEANS` check results, and **Approve / Reject (with reason)** actions so the baseline and ablation runs are not blocked by frontend scope creep.
* **Stage 3+ (Full Command Center & Daily Habit Loop):** Expands into:
  1. **Seamless Two-Level Zoom (`Overview Map` ↔ `Department Console`):** Connected by a top `OVERVIEW` breadcrumb, a persistent amber `AWAITING APPROVAL` header pill, an explicit **`YOU · APPROVER`** node on the Map, operational department mini-cards (`AGENTS | OPS | QUEUE | DONE | AWAITING APPROVAL`), Shared Brain & Ledger Vault counters, labeled cross-department trigger edges, and explicit `ILLUSTRATIVE NUMBERS` badges on unwired/planned modules.
  2. **3-Pane Swarm Console (`Pipeline | Workspace Tree | Active Step Inspector`):** Topped by a Scoped Connected Tools / MCP Header Strip (`BACK OFFICE · CONNECTED TO [QuickBooks] [Stripe] [Plaid] · CAP: HUMAN-ASSISTED`), Conversational Queen Brief + Starter Chips, Live File-Touch Tree, Active Step Inspector with real USD cost footer (`$0.00` for `toolbox/` steps), and searchable auto-scoped `TASK STATUS` stream with explicit pause reasons.
  3. **Optional UI Persona Layer & Live Per-Person Inspector Drawer:** Human names paired with roles (`Maya · Receipt Scanner`, `Rohan · Expense Reconciler`, `Priya · Bank Reconciliation`) under `Admin Controller`, with enterprise toggle-off, immutable Playbook ID logging in `agent_runs`, event-driven `DOING NOW` status, 3-stat strip + sparkline, `PAUSE`, and Manager-routed `MESSAGE` proposing `PLAYBOOK.md` diffs.
  4. **Nightly Match Table, Context-Specific "Asks" Cards & 7:00 AM Morning Digest:** Side-by-side reconciliation table (`0% → 100% MATCHED`), bottom `Review >` / `Decide >` cards, 0-login Slack/email approval cards, 3-part 7:00 AM Morning Digest (`1. What came in` · `2. What went out` · `3. What needs your yes` + USD saved), `synapse status --morning` CLI command, and Monday weekly executive rollup.

**10-Layer Verification Pyramid:** Every phase enforces automated gates before exit: **Vitest** (TS unit tests), **pytest** (Python math, bandit, GNN, and autoencoder unit tests), **Testcontainers** (ephemeral Postgres + Redis integration tests), **pgTAP** (allow/deny RLS proofs on every migration), **Zod ↔ Pydantic OpenAPI contracts**, **Temporal TestWorkflowEnvironment** (simulated 7-day approval timeouts and retries), **Playwright** (full E2E user journey), **k6** (150-node render and 50 concurrent workflows), **ML held-out evals** (GNN precision@3, bandit convergence, autoencoder false-positive rate), and **Trivy / npm-audit / pip-audit** security scans (plus vetted build-time agent config scans).

## 6. Complete 7-Queen & 96-Worker Agent Workforce Catalog

SynapseOS consolidates the 137-node inspiration baseline into **96 distinct, non-redundant Playbook Packages under 7 isolated department Queens (103 total nodes)**. Each row below represents a modular `PLAYBOOK.md` + `toolbox/` + `DONE MEANS` package executed by its parent Queen in a fresh context.

**Implementation Status Legend:** `REAL` = implemented and running today; `PARTIAL` = prototyped with open verification items; `PHASE-A` = active Day-1 build target (the 3 Back Office Finance-Ops Reconciliation playbooks); `PLANNED` = catalog specification deferred to Phase-B/C; `DEFERRED` = explicitly excluded from Day 1 due to hiring-AI regulations or statutory payroll liability.

**Catalog Conventions:** Triggers: `Human click`, `Queen delegation`, `Event`, `Cron`, `Chained`. Autonomy: `HL` (Human-led), `HA` (Human-assisted), `A` (Autonomous). Every worker executes in a fresh context and bypasses LLMLingua-2 on structured JSON, SQL, IDs, and numeric fields.

### 6.1 Sales Swarm — Queen: Sales Orchestrator (16 Workers)

*Goal Decomposition:* Parallel sourcing, enrichment, and sequenced outreach waves. *Consensus:* Verified against `voice.md` and `offer.md`; deduplicated. *LLMLingua-2:* Compresses scraped pages; bypasses emails, CRM IDs, and personalization tokens.

| Worker Agent | Replaces / Absorbs | Trigger | Primary Tool / MCP | Auto. | Builds On | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| ICP Definer | Founder's mental ICP model | Human click | Gemini (structured Q&A) | HL | — | PLANNED |
| Lead Sourcing Coordinator | SDR manual list rotation | Queen delegation | LangGraph sub-orchestrator | HA/A | ICP Definer | PLANNED |
| List Building Agent | Manual prospect assembly | Chained | Apollo / Clay MCP | HA/A | Lead Sourcing Coord. | PLANNED |
| Web & Maps Scraper | Junior listing research | Chained | Firecrawl + Google Maps API | HA/A | List Building Agent | PLANNED |
| Social Mining Agent | Manual LinkedIn browsing (absorbs Warm Intro Finder) | Chained | LinkedIn Sales Nav MCP | HA/A | ICP Definer | PLANNED |
| Database Miner | Manual data-vendor filtering | Chained | Exa / ZoomInfo API | HA/A | ICP Definer | PLANNED |
| Prospect Qualifier | SDR manual lead scoring | Chained | Gemini scoring call | HA/A | Lead Sourcing Coord. | PLANNED |
| Firmographic Appender | Manual company lookup | Chained | Exa + Firecrawl | A | Prospect Qualifier | PLANNED |
| Trigger Event Monitor | Manual news/job checks (absorbs Job Change Alert) | Cron (daily) | News API + LinkedIn MCP | A | Firmographic Appender | PLANNED |
| Outbound Drafter | SDR cold-email drafting | Queen delegation | Gemini + Second Brain RAG | HA | Firmographic App., ICP | PLANNED |
| Subject Line Generator | Copywriter A/B subject tests | Chained | Gemini generation | A | Outbound Drafter | PLANNED |
| Cold Email Sequencer | Manual follow-up spacing | Chained | Gmail / Outlook MCP (draft until approved) | HA/A | Outbound Drafter, Subject Line Gen. | PLANNED |
| LinkedIn Outreach Specialist | Manual connection requests & DMs | Human click / Queen del. | HeyReach / LinkedIn MCP | HA | Outbound Drafter | PLANNED |
| Outreach Cadence Optimizer | Sales ops send-time tuning (absorbs A/B Tester, Referral Tracker) | Cron (weekly) | Gemini analysis over `agent_runs` | A | Cold Email Sequencer | PLANNED |
| Reply Classifier | Manual inbox reply triage | Event (inbound email) | Gmail MCP webhook | A | Cold Email Sequencer | PLANNED |
| Meeting Booker | Manual calendar coordination | Event (positive reply) | Google Calendar MCP | HA/A | Reply Classifier | PLANNED |

### 6.2 Deals Swarm — Queen: Pipeline Commander (17 Workers)

*Goal Decomposition:* Event-driven progression from qualified reply to signed contract. *Consensus:* Pricing validated against `offer.md`; templates verified. *LLMLingua-2:* Compresses call transcripts; bypasses pricing tables, discounts, redlines, and CRM IDs.

| Worker Agent | Replaces / Absorbs | Trigger | Primary Tool / MCP | Auto. | Builds On | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Meeting Recapper | Rep manual call notes | Event (call ends) | Fireflies / Otter MCP | HA/A | — | PLANNED |
| Next-Step Extractor | Manual action-item logging | Chained | Gemini extraction | A | Meeting Recapper | PLANNED |
| CRM Updater | Manual CRM logging | Chained | HubSpot / Salesforce MCP | A | Meeting Recapper, Next-Step Ext. | PLANNED |
| Champion Mapper | Internal advocate tracking | Chained | Gemini transcript analysis | HA | Meeting Recapper | PLANNED |
| Objection Handler | Ad-hoc pushback drafting | Event (objection) | Gemini + Second Brain RAG | HA | Meeting Recapper | PLANNED |
| Competitive Battlecard Generator | Manual enablement battlecards | Human click / Cron (monthly) | Gemini + Research Nexus federation | HA/A | — | PLANNED |
| Pricing Calculator | Manual quote assembly | Human click | Deterministic pricing rules engine | HA/A | — | PLANNED |
| SOW Builder | Manual scope drafting | Chained | Gemini generation | HA | Pricing Calculator | PLANNED |
| Proposal Generator | AE core proposal drafting | Queen delegation | Gemini generation | HA | Pricing Calc., SOW, Champion Mapper | PLANNED |
| Redline Reviewer | Manual contract diffing (absorbs Legal Clause Checker) | Event (redline received) | Gemini diff analysis | HA | Proposal Generator | PLANNED |
| Contract Drafter | Standard agreement drafting | Chained | DocuSign / PandaDoc MCP | HA | Redline Reviewer, Proposal Gen. | PLANNED |
| E-signature Chaser | Manual unsigned doc follow-up | Cron (every 3d) | DocuSign MCP status check | A | Contract Drafter | PLANNED |
| Discount Approval Router | Manual manager pings (absorbs Deal Desk Assistant) | Event (discount requested) | Slack MCP manager ping | HA | Pricing Calculator | PLANNED |
| Deal Risk Scorer | Manager gut-check on deals | Cron (daily) | Gemini CRM signal scoring | A | Meeting Recapper, Champion Mapper | PLANNED |
| Pipeline Stage Updater | Manual CRM stage moves | Chained | HubSpot / Salesforce MCP | A | CRM Updater, Deal Risk Scorer | PLANNED |
| Deal Slippage Alerter | Late detection of stalled deals | Cron (daily) | Slack MCP alert | A | Pipeline Stage Updater | PLANNED |
| Win/Loss Analyzer | Quarterly sales ops review (absorbs Verbal Agreement Logger, Follow-Up Sched., Reference Finder, Negotiation Coach, Renewal/Upsell Spotter) | Cron (monthly) | Gemini closed-deal analysis | HA | Pipeline Stage Updater | PLANNED |

### 6.3 Marketing Swarm — Queen: Campaign Director (16 Workers)

*Goal Decomposition:* Multi-channel launches (research → brief → long-form draft → repurposing). *Consensus:* Aligned to `voice.md`, `old-outputs/` exemplars, and `company.md`. *LLMLingua-2:* Compresses competitor articles; preserves keywords, URLs, and style rules.

| Worker Agent | Replaces / Absorbs | Trigger | Primary Tool / MCP | Auto. | Builds On | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Keyword Researcher | Manual search-intent mining | Human click | Ahrefs / SEMrush MCP | A | — | PLANNED |
| SEO Strategist | Manual content brief writing (SEO + GEO) | Chained | Gemini + Keyword output | HA | Keyword Researcher | PLANNED |
| Content Calendar Planner | Manual editorial scheduling | Human click | Internal calendar model | HA/A | SEO Strategist | PLANNED |
| Content Engine | Long-form content writing (SEO + GEO; absorbs SEO Meta Writer) | Queen delegation | Gemini generation | HA | SEO Strategist | PLANNED |
| Hook Writer | Opening-line brainstorming | Chained | Gemini generation | HA/A | Content Engine | PLANNED |
| Landing Page Copywriter | Conversion page drafting | Human click | Gemini generation | HA | Content Engine, Hook Writer | PLANNED |
| Ad Copy Generator | Paid media variants (absorbs A/B Headline Tester) | Human click | Gemini + Google/Meta Ads MCP | HA | Hook Writer | PLANNED |
| Newsletter Drafter | Weekly newsletter drafting | Cron (weekly) | Gemini + ConvertKit / Mailchimp MCP | HA | Content Engine | PLANNED |
| Social Slicer | Social repurposing (absorbs Community Post Drafter) | Chained | Gemini generation | HA/A | Content Engine | PLANNED |
| Video Script Writer | Video scripts (absorbs Podcast Show Notes Writer) | Human click | Gemini generation | HA | Content Engine | PLANNED |
| Case Study Writer | Manual customer stories | Human click | Gemini + client notes (`client` doc) | HA | — | PLANNED |
| Press Release Drafter | PR boilerplate drafting | Human click | Gemini generation | HA | — | PLANNED |
| Backlink Prospector | Manual link-building outreach | Cron (weekly) | Exa search + email draft | HA/A | Keyword Researcher | PLANNED |
| Brand Voice Auditor | Manual consistency reviews | Cron (weekly) | Gemini + embedding drift vs. `voice.md` | A | — | PLANNED |
| Content Repurposer | Cross-format adaptation | Chained | Gemini generation | A | Content Engine | PLANNED |
| Campaign Performance Summarizer | Weekly marketing analytics | Cron (weekly) | Google Analytics / HubSpot MCP | A | Content Calendar Planner | PLANNED |

### 6.4 Operations Swarm — Queen: Delivery Master (13 Workers)

*Goal Decomposition:* Triggered on Deal Closed-Won for onboarding, portal setup, task assignment, and delivery QA. *Consensus:* Matches signed SOW. *LLMLingua-2:* Compresses meeting logs; bypasses SLA timestamps, deliverables, and ticket IDs.

| Worker Agent | Replaces / Absorbs | Trigger | Primary Tool / MCP | Auto. | Builds On | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Client Kickoff Scheduler | Manual kickoff coordination | Event (closed-won) | Google Calendar MCP | HA/A | — | PLANNED |
| Onboarding Specialist | Manual welcome packets | Queen delegation | Gemini generation | HA | Client Kickoff Sched. | PLANNED |
| Client Portal Provisioner | Manual IT access setup | Chained | Internal auth API | A | Onboarding Specialist | PLANNED |
| SOP Writer | Manual process documentation | Human click | Gemini generation | HA | — | PLANNED |
| Handoff Note Generator | Manual sales-to-delivery brief | Event (closed-won) | Gemini extraction (Deals output) | A | — | PLANNED |
| Task Assigner | Manual PM work distribution | Chained | Asana / Linear MCP | HA/A | Handoff Note Gen. | PLANNED |
| Resource Allocator | Capacity balancing (absorbs Capacity Planner) | Cron (weekly) | Gemini + team calendar API | HA | Task Assigner | PLANNED |
| Project Tracker | Manual board status updates | Chained | Asana / Linear MCP | A | Task Assigner | PLANNED |
| Bottleneck Detector | Late delay identification | Cron (daily) | Gemini analysis over tracker data | A | Project Tracker | PLANNED |
| Status Reporter | Weekly client status emails | Cron (weekly) | Gemini + Gmail MCP | HA | Project Tracker | PLANNED |
| Deliverable QA Checker | Manual spec QA review | Event (submission) | Gemini review vs. signed SOW | HA | Project Tracker | PLANNED |
| Escalation Router | Manual SLA breach triage | Event (SLA breach) | Slack MCP alert | A | Bottleneck Detector | PLANNED |
| Process Auditor | Periodic ops review (absorbs Post-Mortem, Time Tracking, Wiki Updater, Vendor Coord., Agenda Builder) | Cron (monthly) | Gemini analysis over Ops history | HA | Bottleneck Detector, Deliverable QA | PLANNED |

### 6.5 Intelligence Swarm — Queen: Research Nexus (12 Workers)

*Goal Decomposition:* Primary federated responder serving authenticated data requests from peer Queens. *Consensus:* Every claim traced to a cited source; freshness flagged if $> 90$ days. *LLMLingua-2:* Compresses raw crawled corpora; bypasses URLs, dates, and financial figures.

| Worker Agent | Replaces / Absorbs | Trigger | Primary Tool / MCP | Auto. | Builds On | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Company Deep-Dive Analyst | Manual account research | Human click / Federation | Exa + Firecrawl | HA | — | PLANNED |
| Account Enrichment Agent | Bulk firmographic lookup (absorbs Growth Signal Scorer) | Federation / Chained | Exa + Firecrawl | A | Company Deep-Dive | PLANNED |
| Contact Enrichment Agent | Manual contact lookup | Chained | Apollo / Clay MCP | A | Account Enrichment | PLANNED |
| Email Verification Agent | Pre-send bounce checking | Chained | NeverBounce / ZeroBounce API | A | Contact Enrichment | PLANNED |
| Fit Scoring Agent | Manual ICP-fit scoring | Chained | Gemini scoring | A | Account Enrichment | PLANNED |
| Tech Stack Detector | Manual tech-stack lookups (shared with Sales) | Chained / Federation | BuiltWith API | A | Account Enrichment | PLANNED |
| Buying-Committee Mapper | Manual org-charting | Human click / Federation | LinkedIn MCP + Gemini | HA | Contact Enrichment | PLANNED |
| Prospect Dossier Builder | Research analyst account brief | Federation request | Gemini synthesis | HA | Deep-Dive, Buying-Committee Mapper | PLANNED |
| Competitor Watch | Weekly competitor checks (absorbs Patent/Funding Tracker) | Cron (weekly) | Firecrawl + Gemini diff | A | — | PLANNED |
| Market Trend Scanner | Daily industry roundup (absorbs News & Regulatory Monitors) | Cron (daily) | News API + Gemini summary | A | — | PLANNED |
| Sentiment Analyzer | Manual social-mention scan | Cron (daily) | Social listening API | A | — | PLANNED |
| TAM Estimator | Market sizing (absorbs Industry Report Summarizer) | Human click | Gemini + Trend Scanner data | HA | Market Trend Scanner | PLANNED |

### 6.6 Customer Swarm — Queen: Success Orchestrator (10 Workers)

*Goal Decomposition:* Retention monitoring and event-driven ticket triage. *Consensus:* Tone matches `voice.md`; churn alerts require $\ge 2$ independent risk signals. *LLMLingua-2:* Compresses support threads; bypasses ticket IDs, tiers, and telemetry numbers.

| Worker Agent | Replaces / Absorbs | Trigger | Primary Tool / MCP | Auto. | Builds On | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Support Triage | Manual ticket tagging & priority | Event (ticket created) | Zendesk / Intercom MCP | A | — | PLANNED |
| Ticket Summarizer | Thread condensing (absorbs KB Gap Finder) | Chained | Gemini summarization | A | Support Triage | PLANNED |
| FAQ Engine | Reactive help-center writing | Cron (weekly) | Gemini + help-center CMS | HA/A | Ticket Summarizer | PLANNED |
| Escalation Drafter | Manual senior escalation briefs | Event (escalation) | Gemini generation | HA | Support Triage | PLANNED |
| Community Moderator | Manual community moderation | Event (new post) | Discord / Slack MCP | HA/A | — | PLANNED |
| Feedback Categorizer | Manual tagging (absorbs NPS Survey Analyzer) | Chained | Gemini classification | A | Ticket Summarizer | PLANNED |
| Customer Health Scorer | Manual CSM health sheet | Cron (daily) | Gemini + product usage API | A | Feedback Categorizer | PLANNED |
| Churn Predictor | At-risk review (absorbs Renewal Risk & Onboarding Health) | Cron (weekly) | Gemini scoring over Health data | HA | Customer Health Scorer | PLANNED |
| Usage Report Generator | Monthly usage summaries | Cron (monthly) | Product analytics API + Gemini | A | Customer Health Scorer | PLANNED |
| Success Plan Builder | Quarterly CSM success plans | Human click / Queen del. | Gemini generation | HA | Usage Report, Churn Predictor | PLANNED |

### 6.7 Back Office Swarm — Queen: Admin Controller (12 Workers — Phase-A Finance-Ops Beachhead)

*Hard Schema Ceiling:* Every worker below is hard-capped at `max_autonomy_level = human-assisted`—never autonomous regardless of tenant trust score. *Day-1 Scope Boundary:* Phase-A launches strictly with the **3 Finance-Ops Reconciliation playbooks** (`Receipt Scanner`, `Expense Reconciler`, `Bank Reconciliation Agent`). **`HR Screener` and `Payroll Checker` are explicitly excluded from Day 1** due to hiring-AI regulations and statutory payroll liability. *LLMLingua-2:* Compression **strictly disabled** on invoices, bank feeds, ledger entries, tax tables, and financial amounts.

| Worker Agent | Replaces / Absorbs | Trigger | Primary Tool / MCP | Auto. | Builds On | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Receipt Scanner | Manual receipt data entry | Event (receipt upload) | OCR + Ledger API | HA (cap) | — | **PHASE-A** |
| Expense Reconciler | Manual transaction matching + Cost Leak Finder (duplicates, vendor spikes, unapproved spend) | Chained | QuickBooks / Xero / NetSuite | HA (cap) | Receipt Scanner | **PHASE-A** |
| Bank Reconciliation Agent | Manual bank-feed matching + deterministic `$0.00` Re-Check Open Items pass | Cron (overnight 2:00 AM) | Plaid / bank feed API | HA (cap) | Expense Reconciler | **PHASE-A** |
| Invoice Generator | Manual monthly billing | Cron (monthly) | Stripe / QuickBooks MCP (idempotent) | HA (cap) | — | PLANNED |
| Budget Variance Reporter | Manual variance analysis | Cron (monthly) | Ledger MCP + Gemini | HA (cap) | Bank Reconciliation | PLANNED |
| Vendor Payment Scheduler | Manual AP scheduling | Cron (weekly) | QuickBooks / Bill.com MCP | HA (cap) | Bank Reconciliation | PLANNED |
| Bookkeeping Assistant | Junior ledger entry (absorbs Tax Doc Organizer, Contract Filer) | Chained | Ledger MCP (drill-down linked) | HA (cap) | Expense & Bank Rec. | PLANNED |
| Compliance Checklist Tracker | Deadline tracking (absorbs Policy Document Updater) | Cron (weekly) | Gemini + Calendar API | HA (cap) | — | PLANNED |
| HR Screener | Manual resume screening | Event (application) | ATS MCP (Greenhouse / Lever) | HA (cap) | — | DEFERRED (Regulated) |
| Interview Question Drafter | Manual hiring prep | Chained | Gemini generation | HA (cap) | HR Screener | DEFERRED (Regulated) |
| Employee Onboarding Paperwork Agent | HR paperwork (absorbs Reference Check Assistant) | Event (offer accepted) | HRIS MCP (Gusto / Rippling) | HA (cap) | HR Screener | DEFERRED |
| Payroll Checker | Pre-run payroll audit (absorbs PTO Router, Supply Reorder) | Cron (bi-weekly) | Gusto / Rippling MCP | HA (cap) | Bank Reconciliation | DEFERRED (Statutory) |

## 7. Commercialization Strategy, Research Alignment & Phase-A Execution Plan

### 7.1 Single Commercial Wedge & Pricing Structure

SynapseOS does not pitch generic "AI orchestration" or split its commercial message across competing wedges. The first customer story is **exception-first Back Office Finance-Ops Reconciliation** (`Receipt Scanner → Expense Reconciler → Bank Reconciliation Agent` with mandatory human sign-off), sitting cleanly atop clients' existing ledgers. **Regulated HR screening and statutory payroll workflows are explicitly dropped from Day 1.** The Allocator, EMA Trust Layer, and deterministic `toolbox/` scripts act as the built-in **cost-efficiency proof point**, providing auditable Langfuse-style receipts showing exact USD saved per reconciliation batch versus an unthrottled LLM baseline.

| Pricing Option | Commercial Structure | Alignment with Finance-Ops Beachhead |
| :--- | :--- | :--- |
| **Primary: Outcome + Base Fee** | Monthly platform base plus per-reconciled-batch or per-reconciled-invoice outcome fee, backed by human-in-the-loop audit trails. | Matches controller/CFO buying expectations for Day-1 Finance-Ops reconciliation without requiring ERP replacement. |
| **Proof-Point Add-On: Verified Savings Share** | Optional usage tier combining platform fee with a share of verified LLM/token spend saved against an unthrottled baseline. | Activated only after real/pilot customer datasets validate repeatable dollar savings beyond the synthetic benchmark. |
| **Expansion: Open-Core Governance** | Open-source visual Map and base workers; paid enterprise governance (trust scoring, budget caps, audit trails, SSO). | Supports horizontal expansion across the remaining 6 Queens once the Finance-Ops beachhead proves retention. |

### 7.2 Research Alignment (Prospective Collaboration Tracks)

Alongside commercial development, SynapseOS's subsystems align with two prospective academic research areas (listed strictly as technical discussion topics; no formal mentorship or endorsement is implied prior to mutual agreement):

| Research Track | SynapseOS Subsystem | Concrete Technical Artifacts Under Development |
| :--- | :--- | :--- |
| **Game Theory & Resource Allocation** (Discussion track: Dr. Avadh Kishor) | Allocator & Trust Layer | CVXPY Nash Bargaining formulation, PSNE vs. NBS framing, EMA honesty/reputation mechanism, oversubscription fallback analysis, and Stability Lab contention-index retesting. |
| **Multi-Objective Optimization** (Discussion track: Prof. P. K. Singh) | Tuner & Stability Lab | Hybrid GA + Grey Wolf Optimizer tuning $(w_1, w_2, w_3)$ over $(C, L, Q)$, crowding-distance Pareto archive fixes, and real-workload cost/latency sensitivity sweeps. |

### 7.3 Credible Solo Execution Plan: Zero-to-One Stage 0–3 Flow (Phase-A Core vs. Later)

Attempting to build Temporal, LangGraph, Bifrost, Graphiti, Supabase RLS, Redis, OpenFeature, Langfuse, GraphSAGE, an autoencoder, k6, and k3d solo in 12 weeks is not credible. Execution follows a strict **spine-first zero-to-one sequence (Stages 0–3 inside Phase-A Core)**—building an unthrottled Finance-Ops baseline first, injecting the Playbook/Toolbox + Allocator control plane second, reporting step-by-step ablation third, and deferring all multi-tenant scale infrastructure to **Phase-B/C (Later)**.

| Stage | Detailed Step-by-Step Deliverables | Mandatory Exit Gate |
| :--- | :--- | :--- |
| **Phase-A · Stage 0**<br>*Skeleton & Synthetic Benchmark*<br>(Days 1–2) | 1. Create `backend/` (FastAPI + CVXPY), `frontend/` (Next.js + Tailwind), and `fixtures/`.<br>2. Stand up single **Bifrost** proxy container for automatic token/USD cost logging.<br>3. Create minimal **SQLite** schema: `tasks`, `agent_runs`, `reputation`, `approval_queue`.<br>4. Build a fixed **100-record synthetic Finance-Ops fixture set** modeled on one concrete SMB (e.g., a services agency or contractor with fuel cards, supplier bills, and messy PDF receipts) containing deliberate duplicates, vendor spend spikes, tax/rounding mismatches, split payments, and missing POs, with ground-truth labels. | All 100 synthetic SMB fixture records load cleanly; Bifrost logs exact token and USD spend per call to SQLite. |
| **Phase-A · Stage 1**<br>*Minimal Wedge & Baseline*<br>(Days 3–7) | 1. Build **1 Back Office Queen** executing **3 Playbook Packages** (`receipt_scanner/`, `expense_reconciler/` with Cost Leak flags, and `bank_reconciliation/` with `$0.00` Re-Check Open Items pass) using the **Folder-as-Handoff-Contract** (`inputs/ → parsed/ → reconciled/ → exceptions/ → review/checklist.md`), deterministic `toolbox/` scripts (`$0` LLM tokens for exact matching), and `DONE MEANS` checklists (zero HR/Payroll).<br>2. Build a **minimal Approval Queue** (side-by-side conflicting records, `DONE MEANS` checks, Approve / Reject with reason; hard-capped at `human-assisted`).<br>3. Run all 100 synthetic fixtures through the unthrottled **largest Groq model** baseline (`FRONTIER_MODEL` from `.env`, no `toolbox/` shortcuts) to record exact **Baseline USD (list-price estimate), Tokens, Latency, and Match Accuracy**. | Reproducible unthrottled baseline metrics locked in SQLite; zero unapproved ledger writes; 100% of exceptions link both source records. |
| **Phase-A · Stage 2**<br>*Control Plane, Stability Retest & Ablation*<br>(Weeks 2–3 · Days 8–21) | 1. Translate Allocator $F_{\max}$ to real USD/tokens; arbitrate batch budget across the 3 playbooks and concurrent batches; enforce feasible $f_{\min}$ with equal-split fallback under oversubscription.<br>2. Add a second simulated Queen load (replayed Sales trace) in the Stability Lab and retest the **contention-index fix** under $F_{\max}=55$ vs. demand $152$.<br>3. Wire Approval Queue Reject clicks (and ground-truth labels in the benchmark) to approval-rate EMA ($R(t+1) = 0.9 R(t) + 0.1 \cdot \text{approved}(t)$), Thompson tier routing, and **"Fix the Playbook"** versioned `PLAYBOOK.md` diffs.<br>4. Add a nonce cache on HMAC-SHA256 envelopes.<br>5. *(Optional)* Add safe **LLMLingua-2** prose compression with unit-tested numeric/JSON bypass at the end of Stage 2.<br>6. **Ablation:** Report savings step by step on the same 100 synthetic fixtures: **(a) baseline**, **(b) plus `toolbox/` deterministic matching**, **(c) plus tier routing**, **(d) plus compression (optional)**, **(e) plus Allocator**. Publish each step's marginal USD and accuracy change. A null result for any step is reported as such. | **First synthetic benchmark (100 generated records)** published with step-by-step ablation receipts; zero corrupted numbers; **stability retest run and result reported, whether pass or fail**. Dollar claims remain internal until validated on one real or pilot dataset. |
| **Phase-A · Stage 3**<br>*Visual Map, Operator Console & Interview*<br>(Week 4) | 1. Render the hybrid visual 7-Queen Workforce Map with **seamless two-level zoom** (`Overview Map` ↔ `Department Console`, `OVERVIEW` breadcrumb, persistent amber `AWAITING APPROVAL` pill, explicit `YOU · APPROVER` node), operational department mini-cards, labeled trigger edges, readable `PLAYBOOK.md` cards, and `ILLUSTRATIVE NUMBERS` labels on unwired/planned nodes.<br>2. Build the full operator UI deferred from Stage 1: **3-Pane Swarm Console**, Scoped Connected Tools/MCP Header Strip, Conversational Queen Brief + Starter Chips, optional **UI Persona Layer** & **Live Per-Person Inspector Drawer**, Live File-Touch Tree, **Nightly Match** table, bottom **Context-Specific "Asks" Cards**, 0-login Slack/email approval cards, **7:00 AM Morning Decision Digest** (`1. What came in` · `2. What went out` · `3. What needs your yes`), `synapse status --morning` CLI, and Monday executive rollup.<br>3. Wire the guided **Interview → `PLAYBOOK.md`** & Second Brain upload flow so uploading policy docs flips the Back Office Queen from `blocked` to `ready`. | End-to-end demoable product: upload policy → run reconciliation → review Nightly Match & 7:00 AM Digest → inspect ablation & cost-savings receipts. |
| **Phase-B**<br>*(Later — Multi-Tenant Scale)* | First live sandbox ledger connector (QuickBooks/Xero/Stripe) and first real/pilot dataset validation, Temporal durable workflows (7-day pauses), LangGraph manager graphs, self-hosted Supabase Auth + RLS (`pgTAP`), Redis pub/sub, OpenFeature/`flagd` kill-switches, Langfuse evals, and Stripe metering. | Multi-tenant RLS isolation verified via `pgTAP`; durable 7-day approval pause verified via Temporal test SDK; first real/pilot dataset benchmarked; first paying pilot tenants live. |
| **Phase-C**<br>*(Later — Intelligence & Full Fleet)* | Graphiti temporal memory + Ruflo HNSW Second Brain, GraphSAGE GNN priority ranker, autoencoder anomaly detection, online GA+GWO Tuner, k6 load testing, k3d/K8s manifests, incremental rollout of the remaining 6 Queens and 93 Playbook Packages, and the optional **3D Interactive Agent Office UI** (React Three Fiber dual Overview / Walk-In mode; see §7.5). | Held-out bandit convergence, GNN precision@3, and k6 load tests pass before promoting automated intelligence layers; 3D Office view runs at 60fps driven by live WebSocket/SSE telemetry. |

### 7.4 Master Risk Register

| Risk | Severity | Honest Status & Concrete Engineering Mitigation |
| :--- | :--- | :--- |
| **Oversubscription oscillation & divergence (Stability Lab)** | Mitigated (Post-Hoc Cap) | Uncapped retest (`benchmarks/results/stability_retest.json`, $F_{\max}=55$ vs. $152$ on one fixed trace) passed at $K=0.5, 3.0$ and failed at $K=8.0$ (`tail_spread=0.1033`). Post-hoc bounded gain cap (`k_effective <= 1.0`, `benchmarks/results/stability_retest_capped.json`) passes all $K$ (`tail_spread=0.0357 < 0.05`) on that single fixed-trace simulation. |
| **Replay window on HMAC-SHA256 federation** | Mitigated (In-Memory) | **Implemented** in `src/subsystems/federation.py` (`NonceCache` 30-second TTL + 30-second timestamp check). Note: the nonce cache is in-memory and resets on process restart. |
| **LLMLingua-2 corrupting exact business numbers or tool schemas** | Critical | Marked optional in Stage 2; deterministic middleware bypass completely excludes JSON schemas, SQL, dates, invoice IDs, and all Back Office numeric payloads. |
| **Hiring-AI & payroll regulatory exposure** | High | `HR Screener`, `Interview Question Drafter`, and `Payroll Checker` are explicitly excluded from Day 1; Phase-A stays strictly within human-approved Finance-Ops reconciliation. |
| **Commercial license violation (n8n, LiteLLM EE, REA/Rillet IP)** | High | Strict Apache 2.0 / MIT runtime core; zero proprietary code cloning; `n8n` excluded from multi-tenant SaaS; `LiteLLM` kept strictly as backup. |
| **Bandit converging to cheap tier with degraded quality** | Medium | Reward signal tied strictly to ground-truth / human approval without edits—not technical run completion—so rejected cheap outputs immediately penalize that tier's Beta posterior. |

### 7.5 Phase-C Build Prompts: 3D Interactive Agent Office UI (Optional Final-Phase Layer)

To deliver the interactive 3D Agent Office experience (isometric orbit + first-person `Walk In` mode) without delaying Phase-A Finance-Ops delivery, build it in **Phase-C** as a pure presentation layer consuming the exact same FastAPI WebSocket/SSE events, Queen Brief endpoints, and Approval Queue APIs already built in Phase-A/B.

* **Prompt 1 (3D Office Shell & Dual Camera):** Build a Next.js 15 + React Three Fiber (`/office`) low-poly dark-wood and glass floorplan with 5 named zones (`Finance Room`, `Manager Office`, `Operations Floor`, `Second Brain Vault`, `Lounge`), `Overview` (OrbitControls) ↔ `Walk In` (PointerLockControls WASD) toggle, one-click room-jump camera presets, and persistent `Connected` + `AWAITING APPROVAL` header pills at 60fps.
* **Prompt 2 (Live Avatars & WebSocket Telemetry):** Bind `/ws/live` to seated low-poly avatars mapped from `GET /api/agents/catalog` with billboard status pills (`Name · Role`, `Working · exact_matcher.py ($0.00)`, `Needs Approval`), optional ambient idle animations gated behind `Demo Mode`, and click-to-open 420px Live Per-Person Inspector Drawer.
* **Prompt 3 (`[E] to Talk` Proximity Modal):** In `Walk In` mode, show `[E] Talk to {Name} ({Role})` within 3.5 units; pressing `E` opens the existing Conversational Queen Brief modal with scoped Connected Tools strip, starter chips, and Manager-routed `PLAYBOOK.md` diff messaging.
* **Prompt 4 (Team & Activity HUD Overlays):** Add translucent Left Team HUD (`AGENTS ONLINE`, `WORKING NOW`, `BATCH MATCHED %`, `USD SAVED VS. BASELINE`, clickable roster) and Right Live Activity HUD (`$0.00` `toolbox/` runs and clickable `Review >` / `Decide >` Approval Queue cards).

## 8. Methodological Foundations & Glossary

### 8.1 Methodological Foundations (Primary Citations Pending Verification)

Exact paper titles, publication venues, and bibliographic metadata are intentionally omitted from external-facing specifications until independently verified against primary DOI records. SynapseOS draws conceptually on four established research areas:

* **Cooperative Game Theory (Nash Bargaining Solution):** Classical axiomatic bargaining for fair multi-agent resource sharing under concave utility functions.
* **Peer-to-Peer Trust & Social Dilemma Modeling:** Separating transport message integrity from long-term behavioral honesty via exponential moving average reputation discounting.
* **Multi-Objective Evolutionary Metaheuristics:** Hybrid Genetic Algorithm and Grey Wolf Optimization paired with crowding-distance Pareto archive maintenance.
* **Task-Agnostic Prompt Compression & Durable Agent Orchestration:** Token-entropy pruning (LLMLingua-2) combined with deterministic verification gates and human-in-the-loop approval signals.

### 8.2 Core Terminology Glossary

* **Department Queen:** Isolated autonomous manager agent (7 total) that loads versioned Playbook Packages, executes fresh-context worker waves, runs consensus checks, and coordinates cross-department federation.
* **Playbook Package:** Modular role unit (96 total) combining a versioned `PLAYBOOK.md` (`GOAL`, `STEPS`, `RULES`, `DONE MEANS`), a deterministic `toolbox/` of signed-off scripts/templates (\$0 LLM tokens), and an automated proof checklist.
* **Second Brain:** Multi-layer tenant knowledge store combining Graphiti temporal graphs, pgvector HNSW vector chunks, Open GSD canonical `STATE.md` / `CONTEXT.md` files, and tenant-specific Playbooks.
* **Nash Bargaining Solution (NBS):** Cooperative game-theoretic allocation maximizing the product of players' gains above their disagreement points; enforces minimum floor $f_{\min}$ when feasible ($\sum f_{\min} \le F_{\max}$) and falls back to equal split under structural oversubscription.
* **Pareto Front:** Set of non-dominated Allocator weight configurations $(w_1, w_2, w_3)$ where no objective (Cost, Lateness, Quality) can improve without worsening another.
* **Autonomy Ladder:** Three-tier governance model—`Human-led` (draft only), `Human-assisted` (mandatory human approval), and `Autonomous`—bounded by database-enforced ceilings.