"""Programmatically generate README.md results tables from benchmarks/results/*.json."""

from __future__ import annotations

import json
from pathlib import Path

RESULTS = Path("benchmarks/results")


def main() -> None:
    ab_v2 = json.loads((RESULTS / "ablation_v2.json").read_text(encoding="utf-8"))
    st_uncapped = json.loads((RESULTS / "stability_retest.json").read_text(encoding="utf-8"))
    st_capped = json.loads((RESULTS / "stability_retest_capped.json").read_text(encoding="utf-8"))
    last = json.loads((RESULTS / "last_round_evidence.json").read_text(encoding="utf-8"))

    ab_rows = "\n".join(
        f"| {r['label']} | `{r['status']}` | ${r['cost_usd_list_price_estimate']:.6f} | {r['tokens']} | {r['latency_sec']:.3f} | {r['accuracy']:.4f} |"
        for r in ab_v2["rungs"]
    )

    st_rows = "\n".join(
        f"| `K={k}` | {st_uncapped['results_by_k'][k]['verdict']} (`spread={st_uncapped['results_by_k'][k]['tail_spread']}`) | {st_capped['results_by_k'][k]['verdict']} (`spread={st_capped['results_by_k'][k]['tail_spread']}`) |"
        for k in ("0.5", "3.0", "8.0")
    )

    mc = last["allocator_300_instances"]
    mc_rows = "\n".join(
        f"| `{m}` | {mc['metrics'][m]['cost']['mean']:.4f} {mc['metrics'][m]['cost']['ci95']} | {mc['metrics'][m]['lateness']['mean']:.4f} {mc['metrics'][m]['lateness']['ci95']} | {mc['fraction_nash_beats_both_cost_and_lateness'].get(m, '—')} |"
        for m in ("nash", "equal", "proportional", "fcfs")
    )

    v5 = last["v5_holdout"]
    v2_t = last["v2_allowlist_tradeoff"]
    v4_t = last["v4_allowlist_tradeoff"]

    readme = f"""# SynapseOS v4.3 — AI Workforce Operating System (Phase-A)

**Phase-A Beachhead:** Back Office Finance-Ops Reconciliation (`receipt_scanner/`, `expense_reconciler/`, `bank_reconciliation/`) with DB-enforced `CHECK (autonomy_level = 'human-assisted')`, deterministic `$0.00` `toolbox/` scripts, Nash Bargaining budget allocation, EMA Trust, HMAC-SHA256 + 30s nonce federation, and the Stage 3 Operator Console.

## LLM Provider & Cost Accounting (Phase-A)
- **Provider:** Groq OpenAI-compatible API (`https://api.groq.com/openai/v1`) via `GROQ_API_KEY` in `.env`.
- **Baseline Definition:** Baseline = largest Groq model configured in `.env` (`FRONTIER_MODEL`), **not** a frontier proprietary model.
- **Cost Accounting:** Every LLM USD figure is a **list-price estimate** computed from actual token counts using `.env` list prices (`FRONTIER_PRICE_IN_PER_M` / `FRONTIER_PRICE_OUT_PER_M`, `CHEAP_PRICE_IN_PER_M` / `CHEAP_PRICE_OUT_PER_M`).
- **Embeddings:** Removed from Phase-A (deferred to Phase-B/C).

## Programmatic Benchmark Results (from `benchmarks/results/*.json`)

### 1. v2 5-Rung Ablation (`{ab_v2['benchmark']}`)
| Rung | Status | USD (list-price estimate) | Tokens | Latency (s) | Accuracy |
| --- | --- | --- | --- | --- | --- |
{ab_rows}

### 2. Allow-List Trade-Off & v5 Hold-Out
| Dataset | Total | Escalated | Escalation Rate | Confident-Wrong Toolbox | Escalation Recall (Novel) | Final Accuracy |
| --- | --- | --- | --- | --- | --- | --- |
| `v2` (30% ambiguous) | {v2_t['total']} | {v2_t['escalated']} | {v2_t['escalation_rate']} | {v2_t['confident_wrong_toolbox']} | — | — |
| `v4` (hold-out) | {v4_t['total']} | {v4_t['escalated']} | {v4_t['escalation_rate']} | {v4_t['confident_wrong_toolbox']} | {v4_t['escalation_recall_on_novel']} | — |
| `v5` (hold-out, unseen) | {v5['total']} | {v5['escalated']} | {v5['escalation_rate']} | {v5['confident_wrong_toolbox']} | {v5['escalation_recall_on_novel']} | {v5['final_accuracy']} |

### 3. Stability Lab (`F_max={st_uncapped['f_max']}` vs Demand `{st_uncapped['total_demand']}`)
| Gain | Uncapped (`stability_retest.json`) | Capped `k_eff <= {st_capped['cap_k_effective']}` (`stability_retest_capped.json`) |
| --- | --- | --- |
{st_rows}

### 4. Allocator {mc['instances']}-Instance 5-Queen Monte Carlo (`seed={mc['seed']}`)
| Method | Cost Mean & 95% CI | Lateness Mean & 95% CI | Fraction Nash Beats Both |
| --- | --- | --- | --- |
{mc_rows}

## Limitations
- **Synthetic data:** All Phase-A benchmarks (`v1`–`v5`) use generated synthetic SMB records; no external dollar-savings claims are made prior to real/pilot dataset validation.
- **Single-run LLM metrics (`n=1`):** Live Groq baseline and ablation runs in the tables above are single runs (`n=1`); multi-trial `n=3` loops hit Groq `429` rate-limit backoff.
- **Virtual allocator units:** Nash Bargaining simulations use virtual capacity (`F_max`) and workload units (`W_i`) rather than live multi-tenant billing telemetry.
- **HMAC federation (not asymmetric):** Inter-Queen envelopes use shared-secret HMAC-SHA256 with a 30s timestamp + nonce cache; asymmetric ECDSA signing is deferred.
- **6 Queens planned only:** Only Back Office is wired in Phase-A; the remaining 6 Queens in the Stage 3 UI are explicitly labeled `PLANNED / ILLUSTRATIVE NUMBERS`.

## Quickstart & Verification

```bash
pytest -v
python scripts/doctor.py
python -m benchmarks.run_baseline --limit 5
python -m benchmarks.run_baseline
python -m benchmarks.run_ablation_v2
python -m src.cli status --morning
```

See [AGENTS.md](./AGENTS.md) and [docs/synapseos_v4_3_master_report.md](./docs/synapseos_v4_3_master_report.md).
"""
    Path("README.md").write_text(readme, encoding="utf-8")
    print(readme)


if __name__ == "__main__":
    main()
