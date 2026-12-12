# SynapseOS Legacy Prototype Archive Manifest

This directory (`archive/legacy_prototype/`) preserves the pre-v4.3 SynapseOS prototype codebase, experiments, docs, and tests moved via `git mv` so full git history remains intact.

> **DO NOT import from, lint, or execute tests inside `archive/` in active v4.3 code.**

---

## Stage 2 Cherry-Pick Targets (Flagged for Extraction)

| Capability | Exact Archived Path | Notes |
| --- | --- | --- |
| **CVXPY Nash Bargaining Allocator** | `archive/legacy_prototype/synapseos-mvp/backend/app/allocator.py` | Core `solve_nash_allocation` & `calculate_utility`; depends on schemas in `archive/legacy_prototype/synapseos-mvp/backend/app/models.py` |
| **EMA Trust / Reputation Tracker** | `archive/legacy_prototype/synapseos-mvp/backend/app/reputation.py` | SQLite-backed EMA reputation/trust score tracking per Queen |
| **HMAC-SHA256 Federation Envelope** | `archive/legacy_prototype/dept_agents/federation.py` | Direct Queen-to-Queen canonical JSON signing, HMAC-SHA256 verification, replay window, and semantic anomaly checks |
| **Stability Lab / Contention-Index Script** | `archive/legacy_prototype/stability_test_harness.py` | Evaluates Nash Bargaining + reputation feedback convergence vs. cobweb/limit-cycle oscillations |
| **Pytest Suite: Allocator** | `archive/legacy_prototype/synapseos-mvp/backend/tests/test_allocator.py` | Unit tests for CVXPY Nash bargaining allocation |
| **Pytest Suite: Reputation** | `archive/legacy_prototype/synapseos-mvp/backend/tests/test_reputation.py` | Unit tests for EMA reputation updates and persistence |
| **Pytest Suite: Federation** | `archive/legacy_prototype/dept_agents/tests/test_federation.py` | Unit tests for HMAC signing, tampering detection, and replay rejection |
| **Pytest Suite: Stability Harness** | `archive/legacy_prototype/synapseos-mvp/backend/tests/test_stability_harness.py` | Execution & ground-truth spec tests for the stability harness |

---

## Complete Catalog of Archived Directories & Files

### Root-Level Legacy Artifacts
- `archive/legacy_prototype/SynapseOS-COMPLETE.md` — Legacy monolithic architecture and design specification document.
- `archive/legacy_prototype/stability_test_harness.py` — **[Stage 2]** Stability & oscillation / contention-index test harness for Nash + reputation feedback.
- `archive/legacy_prototype/reel_video.mp4` — Legacy demo/promo video asset.

### `archive/legacy_prototype/dept_agents/` (Departmental Queen Agents & Federation Prototype)
- `archive/legacy_prototype/dept_agents/__init__.py` — Package marker for `dept_agents`.
- `archive/legacy_prototype/dept_agents/conftest.py` — Pytest path/fixture configuration for `dept_agents` tests.
- `archive/legacy_prototype/dept_agents/coalition.py` — Prototype coalition formation logic across departmental Queens.
- `archive/legacy_prototype/dept_agents/federation.py` — **[Stage 2]** HMAC-SHA256 signed Queen-to-Queen federation envelope & semantic trust verifier.
- `archive/legacy_prototype/dept_agents/demo_federation.py` — Standalone demonstration script for Queen-to-Queen federation.
- `archive/legacy_prototype/dept_agents/history.py` — SQLite run/event history persistence helper.
- `archive/legacy_prototype/dept_agents/history.db` — Legacy SQLite database snapshot of prototype run history.
- `archive/legacy_prototype/dept_agents/inspect_db.py` — CLI utility to inspect `history.db` tables.
- `archive/legacy_prototype/dept_agents/agents/__init__.py` — Exports `ALL_QUEENS` registry for departmental agents.
- `archive/legacy_prototype/dept_agents/agents/backoffice_queen.py` — Back Office departmental Queen agent definition.
- `archive/legacy_prototype/dept_agents/agents/customer_queen.py` — Customer departmental Queen agent definition.
- `archive/legacy_prototype/dept_agents/agents/deals_queen.py` — Deals departmental Queen agent definition.
- `archive/legacy_prototype/dept_agents/agents/intelligence_queen.py` — Intelligence departmental Queen agent definition.
- `archive/legacy_prototype/dept_agents/agents/marketing_queen.py` — Marketing departmental Queen agent definition.
- `archive/legacy_prototype/dept_agents/agents/operations_queen.py` — Operations departmental Queen agent definition.
- `archive/legacy_prototype/dept_agents/agents/sales_queen.py` — Sales departmental Queen agent definition.
- `archive/legacy_prototype/dept_agents/tests/test_coalition.py` — Legacy pytest suite for coalition logic.
- `archive/legacy_prototype/dept_agents/tests/test_data_layer.py` — Legacy pytest suite for `history.py` data layer.
- `archive/legacy_prototype/dept_agents/tests/test_federation.py` — **[Stage 2]** Pytest suite for HMAC-SHA256 federation protocol.
- `archive/legacy_prototype/dept_agents/tests/test_workers.py` — Legacy pytest suite for departmental Queen worker agents.

### `archive/legacy_prototype/synapseos-mvp/` (Legacy MVP Full-Stack App)
- `archive/legacy_prototype/synapseos-mvp/README.md` — Legacy MVP setup and overview documentation.

#### `synapseos-mvp/backend/`
- `archive/legacy_prototype/synapseos-mvp/backend/README.md` — Legacy FastAPI backend README.
- `archive/legacy_prototype/synapseos-mvp/backend/requirements.txt` — Legacy Python dependencies list.
- `archive/legacy_prototype/synapseos-mvp/backend/reputation.db` — Legacy SQLite database snapshot for Queen reputation scores.
- `archive/legacy_prototype/synapseos-mvp/backend/app/__init__.py` — Backend `app` package marker.
- `archive/legacy_prototype/synapseos-mvp/backend/app/allocator.py` — **[Stage 2]** CVXPY Nash Bargaining allocator (`solve_nash_allocation`, `calculate_utility`).
- `archive/legacy_prototype/synapseos-mvp/backend/app/reputation.py` — **[Stage 2]** EMA trust / reputation tracker with SQLite storage.
- `archive/legacy_prototype/synapseos-mvp/backend/app/models.py` — Pydantic request/response and Queen domain models.
- `archive/legacy_prototype/synapseos-mvp/backend/app/main.py` — Legacy FastAPI application entrypoint and routes.
- `archive/legacy_prototype/synapseos-mvp/backend/app/simulator.py` — Legacy simulation runner comparing allocation methods.
- `archive/legacy_prototype/synapseos-mvp/backend/app/llm_client.py` — Legacy LLM client wrapper for agent calls.
- `archive/legacy_prototype/synapseos-mvp/backend/app/agents/__init__.py` — Legacy backend agents package marker.
- `archive/legacy_prototype/synapseos-mvp/backend/app/agents/sales_queen.py` — Legacy backend Sales Queen agent implementation.
- `archive/legacy_prototype/synapseos-mvp/backend/tests/test_allocator.py` — **[Stage 2]** Pytest suite for CVXPY Nash allocator.
- `archive/legacy_prototype/synapseos-mvp/backend/tests/test_reputation.py` — **[Stage 2]** Pytest suite for EMA reputation tracker.
- `archive/legacy_prototype/synapseos-mvp/backend/tests/test_stability_harness.py` — **[Stage 2]** Pytest suite for stability & oscillation harness.
- `archive/legacy_prototype/synapseos-mvp/backend/tests/test_api.py` — Legacy FastAPI endpoint tests.
- `archive/legacy_prototype/synapseos-mvp/backend/tests/test_sales_queen.py` — Legacy Sales Queen unit tests.
- `archive/legacy_prototype/synapseos-mvp/backend/tests/Untitled-1.txt` — Scratch text artifact from prototype testing.
- `archive/legacy_prototype/synapseos-mvp/backend/tests/Untitled-2.txt` — Scratch text artifact from prototype testing.

#### `synapseos-mvp/frontend/`
- `archive/legacy_prototype/synapseos-mvp/frontend/` — Legacy Next.js / React Three Fiber frontend (`src/app/`, `src/components/`, `src/data/`, `src/lib/`, `src/types/`, `public/`, and Next/TS/ESLint configs).
- `archive/legacy_prototype/synapseos-mvp/chrome-temp/` — Temporary browser profile artifacts from legacy frontend testing.
