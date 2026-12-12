# SynapseOS v4.3 — AI Workforce Operating System (Phase-A)

**Phase-A Beachhead:** Back Office Finance-Ops Reconciliation (`receipt_scanner/`, `expense_reconciler/`, `bank_reconciliation/`) with DB-enforced `CHECK (autonomy_level = 'human-assisted')`, deterministic `$0.00` `toolbox/` scripts, Nash Bargaining budget allocation, EMA Trust, HMAC-SHA256 + 30s nonce federation, and the Stage 3 Operator Console.

## LLM Provider & Cost Accounting (Phase-A)
- **Provider:** Groq OpenAI-compatible API (`https://api.groq.com/openai/v1`) via `GROQ_API_KEY` in `.env`.
- **Baseline Definition:** Baseline = largest Groq model configured in `.env` (`FRONTIER_MODEL`), **not** a frontier proprietary model.
- **Cost Accounting:** Every LLM USD figure is a **list-price estimate** computed from actual token counts using `FRONTIER_PRICE_IN_PER_M` / `FRONTIER_PRICE_OUT_PER_M` and `CHEAP_PRICE_IN_PER_M` / `CHEAP_PRICE_OUT_PER_M` from `.env` (no hardcoded model names or prices).
- **Embeddings:** Removed from Phase-A (local/deferred to Phase-B/C).

## Quickstart & Verification

```bash
pytest -v
python scripts/doctor.py
python -m benchmarks.run_baseline --limit 5
python -m benchmarks.run_baseline
python -m benchmarks.run_ablation
python -m src.cli status --morning
```

See [AGENTS.md](./AGENTS.md) for the binding engineering contract and [docs/synapseos_v4_3_master_report.md](./docs/synapseos_v4_3_master_report.md) for the full technical specification.
