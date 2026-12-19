# Phase-C Security & Supply-Chain Audit (`docs/SECURITY-AUDIT.md`)

- **Date:** 2026-12-19
- **Branch:** `chore/phase-c-audit`
- **Pinned `ecc-agentshield` Version:** `ecc-agentshield@1.6.0` (exact version pinned; never unpinned)

## 1. AgentShield Scan (`npx --yes ecc-agentshield@1.6.0 scan --path .agents/`)
- **Target:** `.agents/` (`190` files scanned; `.claude/` not present in repo)
- **Grade:** `B (80/100)` (`Secrets: 100`, `Permissions: 100`, `Hooks: 100`, `MCP Servers: 100`, `Agents: 0`)
- **Findings:** `0` critical, `0` high, `24` medium (upstream ECC agent markdown files `> 5000` effective characters), `0` low, `1` info (`dangerously-skip-permissions` prohibition in `rules/common-hooks.md`).

## 2. Dependency Audit (`python -m pip_audit -r requirements.txt --no-deps`)
- **Result:** `No known vulnerabilities found` across all pinned SynapseOS dependencies (`fastapi>=0.168.3`, `starlette>=1.11.2`, `uvicorn>=0.44.0`, `cvxpy>=1.9.2`, `pypdf>=7.4.2`, `python-multipart>=0.0.32`, `python-dotenv>=1.2.4`, `pytest>=9.2.0`, `httpx>=0.28.1`, `openai>=2.43.0`).

## 3. Secret & `.env` Tracking Check (`git ls-files .env`)
- **Result:** Empty output (`0` tracked `.env` files). `.env` and API keys are excluded from git tracking.

## 4. `/ponytail-review` of `src/queen/` & Cross-Queen Handoffs
- **SQLite `human-assisted` ceiling:** Enforced via `CHECK (autonomy_level = 'human-assisted')` in `src/db.py` (`tasks`, `agent_runs`, `approval_queue`) and shared `src/queen/_common.py`.
- **Zero auto-send / auto-publish / auto-writeback paths:** Back Office never auto-commits ledger writes; Sales Ops enforces `auto_send = False`; Marketing Ops enforces `auto_publish = False` and read-only Sales Ops attribution.
- **Allow-list fail-closed compliance:** Verified `0` confident-wrong auto-decisions on Back Office v5, Sales Ops V1/Holdout, and Marketing Ops V1/Holdout.
- **HMAC-SHA256 + 30s nonce replay cache:** Enforced on both `POST /api/webhooks/approval-action` and `sales_ops -> marketing_ops` handoffs in `src/subsystems/multi_queen_coordinator.py`.
