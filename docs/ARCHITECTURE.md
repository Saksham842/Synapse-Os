# SynapseOS v4.3 — One-Page Architecture Overview

## 1. Department Fleet (3 Live Queens / 9 Playbooks + 4 Planned)
SynapseOS separates deterministic rule execution from bounded LLM escalation across 7 department Queens:

| Queen | Status | Playbook Packages | Workspace Contract |
| :--- | :--- | :--- | :--- |
| **Back Office** (`back_office`) | **LIVE** | `receipt_scanner`, `expense_reconciler`, `bank_reconciliation` | `workspace/finance-ops/` |
| **Sales Ops** (`sales_ops`) | **LIVE** | `lead_qualifier`, `proposal_drafter`, `crm_hygiene` | `workspace/sales-ops/` |
| **Marketing Swarm** (`marketing_ops`) | **LIVE** | `seo_geo_auditor`, `content_brief_builder`, `campaign_attribution` | `workspace/marketing-ops/` |
| **Deals / Operations / Intelligence / Customer** | **PLANNED** | Unwired (`PLANNED · NO LIVE TELEMETRY`) | — |

## 2. Folder-as-Handoff-Contract & Execution Flow
Every Queen executes fresh-context Playbooks reading and writing strictly through versioned workspace folders (`company/rules.md`, `inputs/`, `parsed/` or `qualified/`, `reconciled/`, `exceptions/`, `review/playbook_diffs/`):

```text
Inputs (PDF / CSV / JSON)
  │
  ▼  [$0.00] Allow-List Fail-Closed toolbox/
  ├── Clean & Allow-Listed ──► Auto-Decided Output (0 confident-wrong on v2/v4/v5)
  └── Ambiguous / Unseen   ──► Bounded LLM Escalation (max 2 retries, Groq)
                                      │
                                      ▼
                        SQLite Approval Queue (CHECK autonomy_level = 'human-assisted')
                          ├── Approve ──► Update Approval-Rate EMA (zero auto ledger writebacks)
                          └── Reject  ──► Propose PLAYBOOK.md diff (never auto-applied)
```

- **Memory Is Unreviewed Context, Not Policy:** Cross-Queen reads (e.g., Marketing `campaign_attribution` reading `workspace/sales-ops/qualified/`) are strictly read-only evidence and cannot override `rules.md` or `PLAYBOOK.md`.

## 3. Control Plane: Weighted Nash Allocator, Trust & Federation
- **Weighted Nash Bargaining Allocator (`src/subsystems/allocator.py`):** Solves $\max_f \sum_i V_i^{\text{eff}} \log(U_i(f_i) - d_i)$ subject to $\sum_i f_i \le F_{\max}$ and $f_i \ge f_{\min}$, falling back cleanly to equal split if $\sum f_{\min} > F_{\max}$.
- **Dual EMA Trust (`src/subsystems/trust.py`):**
  - Per-playbook **Approval-Rate EMA:** $R_{\text{approve}}(t+1) = 0.9 R_{\text{approve}}(t) + 0.1 \cdot \text{approved}(t)$.
  - Per-Queen **Bid-Honesty EMA:** $R_{\text{honesty}}(t+1) = 0.9 R_{\text{honesty}}(t) + 0.1 \cdot \min(1, V_{\text{actual}} / \max(V_{\text{claimed}}, 10^{-6}))$, with $V_{\text{eff}} = R_{\text{approve}} \cdot R_{\text{honesty}} \cdot V_{\text{claimed}}$.
- **Federation & Webhook Security (`src/subsystems/federation.py`):** Inter-Queen handoffs and `POST /api/webhooks/approval-action` enforce HMAC-SHA256 signatures, 30-second timestamp freshness, a 30-second in-memory nonce replay cache (resets on process restart), and reject empty or `"change-me-in-production"` secrets.
