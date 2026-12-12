# SynapseOS — The AI Workforce Operating System

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Next.js-16_Turbopack-black?style=for-the-badge&logo=next.js&logoColor=white)](https://nextjs.org/)
[![Three.js](https://img.shields.io/badge/Three.js-WebGL_60--120FPS-049EF4?style=for-the-badge&logo=three.js&logoColor=white)](https://threejs.org/)
[![CVXPY](https://img.shields.io/badge/CVXPY-Nash_Bargaining-FF6C37?style=for-the-badge)](https://www.cvxpy.org/)
[![Gemini](https://img.shields.io/badge/Google_Gemini-REST_Integration-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)
[![Tests](https://img.shields.io/badge/Tests-8%2F8%20Passed-brightgreen?style=for-the-badge)](./synapseos-mvp/backend)
[![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)](./LICENSE)

---

> **SynapseOS** is an autonomous AI Workforce Operating System: **7 department Queens** delegating to specialized **worker swarms** (lead scraping, outreach drafting, competitive intelligence, SLA sentinels, M&A arbiters, compliance auditing), coordinated through a shared Second Brain and governed by a **Convex Nash Bargaining compute allocator**, a **Bayesian trust defense layer**, and **hardware-aligned pacing controls**.

---

## Table of Contents

1. [Executive Summary & Core Philosophy](#1-executive-summary--core-philosophy)
2. [What Has Been Done (System Evolution & Architecture)](#2-what-has-been-done-system-evolution--architecture)
   - [2.1 Pure Unobstructed Big 3D Swarm Hero Stage](#21-pure-unobstructed-big-3d-swarm-hero-stage)
   - [2.2 Lag-Free GPU-Accelerated 3D Swarm Transitions](#22-lag-free-gpu-accelerated-3d-swarm-transitions)
   - [2.3 Dynamic Alternating Split-Screen Scroll Flow](#23-dynamic-alternating-split-screen-scroll-flow)
   - [2.4 Compact Side HUD Docks (70%+ Swarm Screen Space)](#24-compact-side-hud-docks-70-swarm-screen-space)
   - [2.5 Unified Single WebGL Canvas Engine](#25-unified-single-webgl-canvas-engine)
   - [2.6 Real Autonomous Agent Wiring (The Real Sales Queen)](#26-real-autonomous-agent-wiring-the-real-sales-queen)
   - [2.7 Resilient Multi-Objective Priority Sliders](#27-resilient-multi-objective-priority-sliders)
3. [Mathematical Foundation: Nash Bargaining Resource Allocator](#3-mathematical-foundation-nash-bargaining-resource-allocator)
4. [Real Agent Execution & Nash-Driven Pacing Delay](#4-real-agent-execution--nash-driven-pacing-delay)
5. [Byzantine Swarm Trust Layer: Signing ≠ Honesty](#5-byzantine-swarm-trust-layer-signing--honesty)
6. [Autonomous Department Swarms & Worker Catalog](#6-autonomous-department-swarms--worker-catalog)
7. [Multi-Objective Optimization (Bridge to Phase 2)](#7-multi-objective-optimization-bridge-to-phase-2)
8. [System Architecture & Data Flow](#8-system-architecture--data-flow)
9. [Repository File Tree](#9-repository-file-tree)
10. [Quickstart Guide](#10-quickstart-guide)
11. [REST API & WebSocket Protocol](#11-rest-api--websocket-protocol)
12. [Automated Verification & Test Suite](#12-automated-verification--test-suite)
13. [Academic Research Mapping](#13-academic-research-mapping)

---

## 1. Executive Summary & Core Philosophy

Modern multi-agent enterprise deployments face the **Tragedy of the Commons**: autonomous department orchestrators ("Queens") continuously compete for shared, bounded compute capacity ($F_{\max}$, GPU cluster quota, LLM rate limits). Without game-theoretic mediation:

1. **Greedy First-Come-First-Served (FCFS / PSNE)**:
   - Early aggressive agents claim unconstrained allocations ($f_i^*$), exhausting the shared capacity pool.
   - Subsequent agents starve ($f_i \to f_{\min}$), missing execution deadlines by massive margins and driving total system utility deeply negative (**$-25.98\text{ pts}$**).
2. **Suboptimality of Static Equal Split ($F_{\max}/n$)**:
   - Dividing resources blindly treats all tasks identically, ignoring task value ($V_i$), workload size ($W_i$), and SLA latency deadlines ($D_i$).
3. **The Authenticated Misreporting Problem (Signing $\ne$ Honesty)**:
   - Cryptographic signatures (mTLS, JWT, ECDSA) prove message provenance, but cannot detect when an authenticated Queen truthfully signs an exaggerated bid ($V=25.0$) to hoard cycles.
4. **Abstract Allocation vs. Real Worker Pacing Gap**:
   - Theoretical compute schedulers often calculate an allocation $f_i$ that is disconnected from execution. SynapseOS couples the mathematical Nash Bargaining solution directly into **real worker execution pacing delays**, slowing or accelerating real LLM worker execution based on granted cycle capacity.

SynapseOS unites **Cooperative Game Theory**, **Convex Conic Optimization**, **Bayesian Reputation Tracking**, **Real Agentic Task Pipelines**, and a **60–120 FPS Three.js WebGL visualization engine** into a unified enterprise operating system.

---

## 2. What Has Been Done (System Evolution & Architecture)

### 2.1 Pure Unobstructed Big 3D Swarm Hero Stage
- **Fullscreen Centerpiece**: On initial page load (`0.00 – 0.05` scroll), the application opens into a pure, grand 3D swarm (`100vw × 100vh`).
- **Complete Visual De-Cluttering**: All obstructive overlay elements (badges, introductory paragraphs, telemetry chips, floating prompt pills, and vertical navigation dots) were eliminated from the starting screen.
- **Immediate Cosmic Immersion**: Users are greeted directly by the living constellation of 7 orbiting department Queens, the pulsating central **Nash Arbitrator Core**, dynamic gyroscopic gimbal rings, and an ambient cloud of 6,500 glowing neural particles.
- **Zero Edge Cropping**: Swarm node radii, orbit geometry (`ringRadius: 4.1`), and starting camera focal distance ($Z = 12.2$) are mathematically calibrated to fit completely within the viewport on any aspect ratio with generous breathing room.

### 2.2 Lag-Free GPU-Accelerated 3D Swarm Transitions
- **The Problem Solved**: Previously, shifting the swarm from the center to the right resized the canvas container via CSS transitions (`width: 100% -> 54%`). This caused Three.js's `ResizeObserver` to reallocate WebGL framebuffers and execute `gl.setSize(...)` 60 times per second, generating severe frame drops and browser stutter.
- **The Zero-Lag Solution**:
  - The WebGL Canvas container is locked at a permanent, invariant `fixed, inset: 0, width: 100vw, height: 100vh`.
  - Swarm horizontal translation is performed **purely in 3D WebGL space on the GPU** via `rootSwarmGroupRef.current.position.x` inside `useFrame`, using continuous mathematical interpolation and smoothstep easing (`t * t * (3 - 2 * t)`).
  - **Zero DOM layout reflows, zero buffer reallocations, and a rock-solid 60–120 FPS**.

### 2.3 Dynamic Alternating Split-Screen Scroll Flow
As the user scrolls down the page, the 3D swarm moves dynamically to make room for interactive command sections:
```
Scroll Progress    Swarm 3D Position    Active Content Columns
──────────────────────────────────────────────────────────────────────────────────────────
0.00 – 0.05        Centered (X = 0)     Hero Stage (Pure Fullscreen 3D Swarm)
0.05 – 0.22        Glides to Right      Smooth, gradual cinematic glide (+3.1)
0.22 – 0.44        Right Side (X=+3.1)  Left Column: Phase 02 (7 Queens) & Phase 03 (Workers)
0.44 – 0.53        Swift Glide to Left  Snappy leftward glide (-3.1) with dampFactor: 8.5
0.53 – 1.00        Left Side (X=-3.1)   Right Column: Phase 04 (Benchmark), Phase 05 (Sliders),
                                                     Phase 06 (Byzantine Trust Defense)
```

### 2.4 Compact Side HUD Docks (70%+ Swarm Screen Space)
- **Compact Dock Architecture**: Side content columns are tightly constrained to `maxWidth: 380px`, opening up over **70% of the screen width** exclusively for the 3D swarm.
- **High-Density Command Aesthetic**:
  - **Phase 02 (The 7 Department Queens)**: 2-column grid (`repeat(2, 1fr)`) with compact badges, department color indicators, and 4 compute telemetry chips (`Compute Pool`, `Nash Gain`, `FCFS Gap`, `Equal Surplus`).
  - **Phase 03 (Autonomous Worker Fleet)**: Interactive department selector pills, worker load meters (`88% load`), and capability skill tags.
  - **Phase 04 (Mathematical Optimization)**: Real-time Recharts grouped bar chart showing total system utility across Nash, Equal Split, and FCFS.
  - **Phase 05 (Dynamic Priority Wave)**: Multi-objective weight sliders ($w_1, w_2, w_3$) with instant live recalculation.
  - **Phase 06 (Byzantine Trust Defense)**: Interactive dishonest bid injection console and Bayesian reputation decay log.

### 2.5 Unified Single WebGL Canvas Engine
- Replaced fragmented canvas instances with a single, persistent WebGL Canvas mounted at the root (`CinematicCanvas.tsx`), dynamically imported with `{ ssr: false }` to guarantee zero server-side execution.
- Shared Zustand state store (`useSynapseStore`) synchronizes 3D node clicks, camera swooping, and drawer drilldowns with DOM interactions.

### 2.6 Real Autonomous Agent Wiring (The Real Sales Queen)
- **Transition from Pure Simulation to Real Execution**: The Sales Queen has been transformed into a **live agent execution pipeline** backed by real LLM workers:
  1. **Lead Scraper Worker**: Synthesizes or scrapes targeted enterprise accounts matching specified company size, ICP, and market criteria.
  2. **Outbound Drafter Worker**: Crafts high-conversion, personalized executive outreach emails targeting decision makers.
  3. **Nash Pacing Governor**: Solves the real Nash Bargaining problem against the other 6 queens, translating granted $f_i$ into dynamic execution pacing delay.
  4. **Bayesian Outcome Reporter**: Measures actual vs claimed value, updating reputation $R_i$ in SQLite (`reputation.db`).
- **Mode Transparency**: The UI never assumes mode; it reads `"mode": "live"` or `"mode": "mock"` directly from the API response payload. Non-sales queens are marked with a muted `SIMULATED` badge, while the Sales Queen displays a vibrant `LIVE` (green) or `MOCK` (amber) badge.

### 2.7 Resilient Multi-Objective Priority Sliders
- Added defensive parameter extraction and safe optional defaults in both `PrioritySliders.tsx` and `page.tsx`.
- Guaranteed crash-free hot reloads and zero `TypeError` disruptions when telemetry streams bootstrap or re-connect.

---

## 3. Mathematical Foundation: Nash Bargaining Resource Allocator

### 3.1 Individual Queen Payoff Function

For Queen $i$, given allocated CPU cycle rate $f_i$ (in k-cycles/sec):

$$T_i = \frac{W_i}{f_i} \quad \text{(Execution Latency in seconds)}$$

$$\text{breach}_i = \max\left(0, \frac{W_i}{f_i} - D_i\right) \quad \text{(SLA Miss Duration)}$$

$$U_i(f_i) = w_1 \cdot V_i^{\text{eff}} - w_2 \cdot f_i^2 - w_3 \cdot \text{breach}_i$$

- **Dynamic Power Cost ($f_i^2$)**: Dynamic CPU power dissipation scales quadratically with clock frequency ($P \propto f^2$) in standard DVFS hardware models. This ensures strict concavity.
- **Strict Concavity**: Since $W_i/f_i$ is strictly convex for $f_i > 0$, the penalty term $\max(0, W_i/f_i - D_i)$ is convex, meaning its negation is concave. The sum of concave terms yields a strictly concave utility $U_i(f_i)$, guaranteeing a unique global optimum.

### 3.2 The Logarithmic Convex Optimization Problem

The Nash Bargaining Solution maximizes the product of net utility gains above disagreement fallback $d_i = 0$:

$$\max_{f} \prod_{i=1}^{n} (U_i(f_i) - d_i) \iff \max_{f} \sum_{i=1}^{n} \ln\left(U_i(f_i) - d_i\right)$$

$$\text{subject to:} \quad \sum_{i=1}^{n} f_i \le F_{\max}, \quad f_i \ge f_{\min} \quad \forall i$$

Solved in $<15\text{ms}$ in Python via **CVXPY** with conic interior-point solvers (**Clarabel**, **ECOS**, **SCS**).

### 3.3 Experimental Benchmark ($F_{\max} = 25.0, w_1=1.0, w_2=0.01, w_3=2.0$)

| Department Queen | $V_i$ | Workload $W_i$ | Deadline $D_i$ | Nash Allocation $f_i$ ($U_i$) | Equal Split ($U_i$) | Greedy FCFS ($U_i$) |
|---|---|---|---|---|---|---|
| **Sales** | 10.0 | 40.0 k-cyc | 1.0 s | **8.94** (+2.25) | 8.33 (+1.71) | 15.87 (+4.44) |
| **Marketing** | 6.0 | 30.0 k-cyc | 1.5 s | **9.01** (+1.53) | 8.33 (+1.11) | 8.13 (+1.59) |
| **Intelligence** | 4.0 | 20.0 k-cyc | 2.0 s | **7.04** (+1.83) | 8.33 (+2.51) | 1.00 (**-32.01**) |
| **Total System Utility** | — | — | — | **+5.61 pts** | **+5.32 pts** | **-25.98 pts** |

- **Starvation Elimination**: $\Delta U_{\text{FCFS}} = +5.61 - (-25.98) = \mathbf{+31.59\text{ pts}}$ *(Greedy FCFS starves Intelligence, destroying enterprise utility)*.
- **Cooperative Pareto Surplus**: $\Delta U_{\text{Equal}} = +5.61 - (+5.32) = \mathbf{+0.29\text{ pts}}$.

---

## 4. Real Agent Execution & Nash-Driven Pacing Delay

A core breakthrough in SynapseOS is bridging mathematical allocation directly into **asynchronous worker execution pacing**:

```
 ┌──────────────────┐
 │ Enterprise Goal  │  (e.g., "Outbound campaign for Series B SaaS")
 └────────┬─────────┘
          │
          ▼
 ┌─────────────────────────────────────────────────────────────┐
 │ 1. Queen Bidding & Nash Bargaining Solver                  │
 │    - Sales Queen submits bid (V=10.0, W=40.0, D=20.0s)      │
 │    - Contends with 6 Queens for pool F_max                  │
 │    - CVXPY solves optimal f_i                               │
 └────────┬────────────────────────────────────────────────────┘
          │
          ├──────────────────────────────────────────┐
          ▼                                          ▼
   Under Contention                           Generous Capacity
   (F_max = 3.0 k-cyc)                        (F_max = 50.0 k-cyc)
   Allocation: f_i = 0.60 k-cyc               Allocation: f_i = 9.87 k-cyc
   Pacing Delay: 2.59s / step                 Pacing Delay: 0.05s / step
          │                                          │
          └────────────────────┬─────────────────────┘
                               │
                               ▼
 ┌─────────────────────────────────────────────────────────────┐
 │ 2. Autonomous Worker Pipeline                               │
 │    Worker 1: Lead Scraper (Google Gemini / Mock Fallback)   │
 │    [Pacing Delay Applied based on f_i]                     │
 │    Worker 2: Outbound Drafter (Personalized Outreach)       │
 │    [Pacing Delay Applied based on f_i]                     │
 └────────┬────────────────────────────────────────────────────┘
          │
          ▼
 ┌─────────────────────────────────────────────────────────────┐
 │ 3. Realized Outcome & Bayesian Trust Update                 │
 │    - Measures actual workload W_actual and token count      │
 │    - Computes accuracy = min(claim, actual)/max(...)        │
 │    - Updates reputation score R_Sales in SQLite             │
 └─────────────────────────────────────────────────────────────┘
```

### Dynamic Pacing Formula
The worker step pacing delay $\Delta t_{\text{pace}}$ is inversely proportional to the granted cycle rate $f_i$:

$$\Delta t_{\text{pace}} = \max\left(0.05, \min\left(4.0, \Delta t_{\text{ref}} \cdot \frac{f_{\text{ref}}}{f_i}\right)\right)$$

- High capacity grant $\implies$ minimal pacing delay ($\approx 0.05\,\text{s}$), instantaneous batch generation.
- Contended capacity grant $\implies$ higher pacing delay ($\approx 2.59\,\text{s}$), throttling worker generation rate to respect hardware limits.

---

## 5. Byzantine Swarm Trust Layer: Signing ≠ Honesty

To prevent authenticated Queens from exaggerating task priority ($V=25.0$ instead of $4.0$) to capture excess compute:

1. **Outcome Verification**:
   $$\text{accuracy}_i(t) = \frac{\min(\text{claimed}_i, \text{actual}_i)}{\max(\text{claimed}_i, \text{actual}_i)}$$
2. **Bayesian Exponential Decay (SQLite `reputation.db`)**:
   $$R_i(t+1) = \alpha \cdot R_i(t) + (1-\alpha) \cdot \text{accuracy}_i(t) \quad (\alpha = 0.90)$$
3. **Effective Priority Weight**:
   $$V_i^{\text{eff}} = R_i \cdot V_i^{\text{claimed}}$$
4. **Live Visual Feedback**:
   - $R_i \ge 0.85$: Honest Green halo ring in 3D.
   - $0.50 \le R_i < 0.85$: Cautious Orange halo ring.
   - $R_i < 0.50$: Penalized Red halo ring with priority discounts.

---

## 6. Autonomous Department Swarms & Worker Catalog

SynapseOS coordinates an enterprise hierarchy across 7 departmental Queens:

```
                                  ┌──────────────────────────┐
                                  │   Nash Arbitrator Core   │
                                  │   Resource Allocator     │
                                  └────────────┬─────────────┘
          ┌───────────────┬────────────────────┼───────────────────┬───────────────┐
          ▼               ▼                    ▼                   ▼               ▼
    [Sales Queen]   [Marketing Queen]    [Operations Queen]   [Intell Queen]  [Customer Queen]
    (REAL AGENT)      (SIMULATED)          (SIMULATED)         (SIMULATED)     (SIMULATED)
          │               │                    │                   │               │
    ┌─────┴─────┐         │              ┌─────┴─────┐             │         ┌─────┴─────┐
    ▼           ▼         ▼              ▼           ▼             ▼         ▼           ▼
   Lead      Outbound  Audience       Compute      Cache        Signal   Sentiment   Retention
  Scraper    Drafter   Modeler        Balancer  Coordinator   Harvester    Radar       Agent
```

| Department | Queen Status | Autonomous Worker Swarm | Core Skills & Tool Interfaces |
|---|---|---|---|
| **Sales** | **REAL AGENT** | `Lead Scraper`, `Outbound Drafter`, `Pipeline Scorer` | `parse_dom`, `extract_schema`, `enrich_company`, `context_inject`, `gemini_rest`, `crm_sync` |
| **Marketing** | Simulated | `Audience Modeler`, `Copy Matrix Generator`, `Channel Allocator` | `cluster_embeddings`, `variant_matrix`, `ad_spend_optimizer`, `token_stream` |
| **Operations** | Simulated | `Compute Balancer`, `Cache Coordinator`, `Latency Sentinel` | `profiler_hook`, `lru_evict`, `ping_mesh`, `circuit_breaker`, `load_shedder` |
| **Intelligence**| Simulated | `Signal Harvester`, `Competitor Watcher`, `Synthesis Node` | `rss_poll`, `sec_edgar_parse`, `graph_link_prediction`, `sentiment_check` |
| **Customer** | Simulated | `Sentiment Radar`, `Retention Agent`, `Resolution Synthesizer` | `nlp_emotion`, `churn_risk_score`, `knowledge_rag`, `ticket_escalator` |
| **Back Office** | Simulated | `Invoice Reconciler`, `Ledger Validator`, `Compliance Auditor` | `ocr_table_extract`, `double_entry_check`, `audit_trail_hash`, `pci_dss_scan` |
| **Deals** | Simulated | `Term Sheet Analyzer`, `Valuation Modeler`, `Concession Arbiter` | `legal_ner`, `dcf_sensitivity`, `redline_diff`, `pareto_frontier_bargaining` |

---

## 7. Multi-Objective Optimization (Bridge to Phase 2)

System weights $(w_1, w_2, w_3)$ govern conflicting enterprise priorities:
- **Cost**: $C = \sum f_i^2$
- **Latency / SLA Miss**: $L = \sum \max(0, T_i - D_i)$
- **Quality**: $Q = \sum (V_i \cdot \text{confidence}_i)$

In Phase 2, weight sliders are automated via **Prof. Pramod Kumar Singh's Hybrid Genetic Algorithm + Grey Wolf Optimizer (Soft Computing 2022)**, finding non-dominated solutions along the 3D Pareto frontier.

---

## 8. System Architecture & Data Flow

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                                   SYNAPSEOS FRONTEND                                   │
│                                                                                        │
│  ┌── Fixed 100vw × 100vh WebGL Canvas Stage (Zero Resize Lag) ──────────────────────┐  │
│  │  Three.js 60–120 FPS GPU Render  ·  Mathematical Dampening Translation           │  │
│  │  Pulsating Nash Arbitrator Core  ·  Dynamic Bayesian 3D Trust Halos              │  │
│  │  7 Queen Nodes  ·  Synaptic Web Lines  ·  6,500-Point Cosmic Cloud                │  │
│  └──────────────────────────────────────────────────────────────────────────────────┘  │
│                                                                                        │
│  ┌── Alternating Scroll Content Docks (maxWidth: 380px, 70%+ Open Space) ───────────┐  │
│  │  Phase 01: Pure Hero Swarm  ·  Phase 02: 7 Queens Grid + Real Sales Queen Panel   │  │
│  │  Phase 03: Worker Fleet     ·  Phase 04: Benchmark Chart                         │  │
│  │  Phase 05: Priority Sliders ·  Phase 06: Byzantine Trust Defense Console          │  │
│  └──────────────────────────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────▲─────────────────────────────────────────────┘
                                           │  WebSocket /ws/live (every 3–4s)
                                           │  HTTP POST /agents/sales/run
                                           │  HTTP POST /allocate, /report_outcome
┌──────────────────────────────────────────▼─────────────────────────────────────────────┐
│                                    FASTAPI BACKEND                                     │
│                                                                                        │
│  app.agents.sales_queen : Real Multi-Worker Agent Chain with Nash Pacing Throttling   │
│  app.llm_client         : Google Gemini REST Client with Resilient Mock Fallback       │
│  app.allocator          : CVXPY Nash Bargaining Optimizer (Clarabel / ECOS / SCS)      │
│  app.reputation         : SQLite Bayesian Trust Engine (Decay R_i & Verification)      │
│  app.simulator          : 50-Round Ring Buffer & Autonomous Workload Generator         │
│  app.main               : Asynchronous REST Endpoints + WebSocket Streaming            │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 9. Repository File Tree

```
SynapseOS/
├── README.md                                # Master Unified Documentation (This File)
├── SynapseOS-COMPLETE.md                    # 1,600-Line Master PRD / TRD / Swarm Spec
│
└── synapseos-mvp/                           # Live Working Implementation
    ├── README.md                            # Implementation Reference
    │
    ├── backend/                             # Python 3.10+ / FastAPI / CVXPY
    │   ├── app/
    │   │   ├── main.py                      # REST Endpoints + WebSocket Broadcaster
    │   │   ├── allocator.py                 # CVXPY Nash Bargaining, Equal Split, & FCFS
    │   │   ├── reputation.py                # SQLite Bayesian Trust Factor R_i Tracking
    │   │   ├── simulator.py                 # Rolling Ring Buffer & Live Workload Gen
    │   │   ├── models.py                    # Pydantic Schemas & Bidding Contracts
    │   │   ├── llm_client.py                # Gemini REST Client with Mock Engine
    │   │   └── agents/
    │   │       ├── __init__.py
    │   │       └── sales_queen.py           # Real Sales Queen Agent + Nash Pacing
    │   ├── tests/                           # 8/8 Automated Pytest Verification Suite
    │   │   └── test_allocator.py            # Academic Reproduction & Endpoint Tests
    │   ├── reputation.db                    # Persistent SQLite Trust Database
    │   └── requirements.txt                 # fastapi, uvicorn, cvxpy, httpx, google-generativeai
    │
    └── frontend/                            # Next.js 16 (Turbopack) / React 19 / Three.js
        ├── src/
        │   ├── app/
        │   │   ├── page.tsx                 # Main Scroll-Driven 3D Swarm & Sales HUD
        │   │   ├── layout.tsx               # Root Layout & Cybernetic Theme
        │   │   ├── globals.css              # Styling Tokens & Typography
        │   │   └── experience/              # Extended Cinematic Odyssey
        │   │       └── page.tsx
        │   ├── components/
        │   │   ├── CinematicCanvas.tsx      # Unified 100vw × 100vh Three.js Canvas
        │   │   ├── SalesAgentPanel.tsx      # Real Sales Queen Console & Mode Badges
        │   │   ├── PrioritySliders.tsx      # Resilient Multi-Objective Weight Tuner
        │   │   ├── UtilityComparisonChart.tsx # Recharts Nash vs Baseline Grouped Bars
        │   │   ├── ReputationTester.tsx     # Byzantine Attack Simulation Console
        │   │   ├── SwarmInspectorDeck.tsx   # Detailed Worker Fleet Inspection Deck
        │   │   └── experience/
        │   │       ├── SynapseScene.tsx     # GPU-Translated 3D Swarm & Camera Rig
        │   │       └── ContentPanel.tsx     # Slide-Out Worker Skills Drawer
        │   ├── lib/
        │   │   └── store.ts                 # Zustand State Store & Department Catalog
        │   └── types/
        │       └── index.ts                 # TypeScript Telemetry Interfaces
        └── package.json
```

---

## 10. Quickstart Guide

### Prerequisites
- **Python**: 3.10+ (tested on 3.11, 3.12, 3.13)
- **Node.js**: 18+ & npm

### Step 1: Start the Backend (FastAPI + CVXPY)
```powershell
cd c:\Users\acer\Desktop\SynapseOS\synapseos-mvp\backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```
*Health Check:* Visit `http://localhost:8000/health` (returns JSON status).

*(Optional for Live Generative LLM Execution)*:
```powershell
$env:GEMINI_API_KEY="your-gemini-api-key"
```

### Step 2: Start the Frontend (Next.js 16 Turbopack)
```powershell
cd c:\Users\acer\Desktop\SynapseOS\synapseos-mvp\frontend
npm install
npm run dev
```

### Step 3: Run the Real Sales Agent from the Console
- Visit **`http://localhost:3000`**.
- Scroll to **Phase 02 (02 Constellation)**.
- Notice the **`SIMULATED`** badges on non-Sales queens.
- In the **Sales Queen Real Agent** panel directly below the queen grid, click **"Run Sales Queen Real Agent"**.
- Watch the 3-step live animated progress indicator (*Solving Nash Bargaining* $\to$ *Lead Scraper* $\to$ *Outbound Drafter*).
- Observe the real $f_i$ allocation, pacing delay, token counter, and live mode badge (`LIVE` or `MOCK`).

---

## 11. REST API & WebSocket Protocol

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/agents/sales/run` | **Executes Real Sales Queen pipeline** under Nash allocation constraints |
| `GET` | `/health` | Service health, solver status, and simulator ring buffer state |
| `POST` | `/allocate` | Solves Nash Bargaining, Equal Split, and FCFS for custom bids |
| `POST` | `/report_outcome` | Submits realized vs claimed output; updates Bayesian trust score |
| `GET` | `/reputation` | Lists current Bayesian reputation factor $R_i$ for all Queens |
| `POST` | `/reputation/reset` | Resets all Queen reputation scores to baseline ($1.00$) |
| `GET` | `/simulation/latest` | Returns most recent simulation round from ring buffer |
| `GET` | `/simulation/history` | Returns historical simulation rounds (up to 50) |
| `POST` | `/simulation/weights` | Updates active $(w_1, w_2, w_3)$ optimization weights |
| `WS` | `/ws/live` | Real-time WebSocket broadcasting every simulation tick |

### Detailed Specification: `POST /agents/sales/run`

#### Request Payload
```json
{
  "goal": "Enterprise outbound lead generation",
  "target_desc": "B2B SaaS companies with 50-200 employees",
  "num_leads": 3,
  "deadline_s": 20.0,
  "forced_f_max": 25.0
}
```

#### Response Payload
```json
{
  "department": "Sales",
  "goal": "Enterprise outbound lead generation",
  "target_desc": "B2B SaaS companies with 50-200 employees",
  "leads": [
    {
      "name": "Alex Chen",
      "title": "VP of Engineering",
      "company": "CloudScale AI",
      "fit_reason": "Rapidly scaling LLM infrastructure with compute bottlenecks"
    }
  ],
  "emails": [
    {
      "recipient": "Alex Chen",
      "subject": "Eliminating agent compute starvation at CloudScale AI",
      "body": "Hi Alex, I noticed CloudScale's rapid expansion in multi-agent workflows...",
      "tokens": 284
    }
  ],
  "elapsed_seconds": 3.42,
  "tokens_used": 1150,
  "mode": "mock",
  "allocation": {
    "f_i": 2.50,
    "claimed_V": 10.0,
    "claimed_W": 40.0,
    "actual_W": 38.2,
    "deadline_s": 20.0,
    "reputation_before": 0.703,
    "reputation_after": 0.718,
    "pacing_delay_s": 0.40,
    "F_max": 25.0
  }
}
```

---

## 12. Automated Verification & Test Suite

Run the full automated test suite:
```powershell
cd c:\Users\acer\Desktop\SynapseOS\synapseos-mvp\backend
python -m pytest -v
```

### Verified Test Suites:
1. `test_nash_known_case_verification`: Exact reproduction of academic paper benchmark numbers within $\pm 0.1$.
2. `test_comparison_baselines_hierarchy`: Validates the strict utility hierarchy $U_{\text{NBS}} > U_{\text{Equal}} \gg U_{\text{FCFS}}$.
3. `test_health_endpoint`: Verifies API availability and background simulator health.
4. `test_allocate_endpoint`: Verifies JSON contract conformity and positive cycle allocations.
5. `test_outcome_report_and_reputation`: Tests SQLite Bayesian updates and verification mechanics.
6. `test_simulation_latest_endpoint`: Validates rolling ring buffer payload delivery.
7. `test_reputation_decay_on_dishonest_claim`: Verifies mathematical decay and rehabilitation of $R_i$ under misreported claims.
8. `test_sales_agent_pacing_and_execution`: Validates real Nash Bargaining pacing modulation ($f_i = 0.60$ under contention vs $f_i = 9.87$ under generous capacity) and Bayesian outcome reporting.

---

## 13. Academic Research Mapping

| Concept | Implementation in SynapseOS | Correct Academic Source |
|---|---|---|
| P2P Trust & Social Dilemma | Bayesian reputation decay $R_i$ discounting bid weights | Kishor & Niyogi, *"An Efficient Approach to Resolve Social Dilemma in P2P Networks,"* AINA 2023 |
| CPU Cycle Offloading ($W_i, f_i, T_i=W_i/f_i$) | Convex Nash allocator payoff structure | Kumar, Kishor, Samariya, Zomaya, *"An Autonomic Workload Prediction and Resource Allocation Framework for Fog-Enabled Industrial IoT,"* IEEE IoT Journal 2023 |
| Nash Bargaining Solution (NBS) | Logarithmic convex optimization program via CVXPY | Classical cooperative game theory (John Nash, 1950) |
| Hybrid GA + Grey Wolf Optimizer | Multi-objective weight search across Pareto frontier | Jain, Nagar, Singh, Dhar, *"A Hybrid Learning-Based Genetic and Grey-Wolf Optimizer for Global Optimization,"* Soft Computing 2022 |

---

*SynapseOS — Built for autonomous multi-agent coordination, game-theoretic compute fairness, and resilient decentralized intelligence.*
