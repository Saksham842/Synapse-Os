"""Programmatically generate README.md results tables from benchmarks/results/*.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.queen.marketing_ops import run_marketing_ops_queen
from src.queen.sales_ops import run_sales_ops_queen

RESULTS = Path("benchmarks/results")


def main() -> None:
    ab_v2 = json.loads((RESULTS / "ablation_v2.json").read_text(encoding="utf-8"))
    st_uncapped = json.loads((RESULTS / "stability_retest.json").read_text(encoding="utf-8"))
    st_capped = json.loads((RESULTS / "stability_retest_capped.json").read_text(encoding="utf-8"))
    last = json.loads((RESULTS / "last_round_evidence.json").read_text(encoding="utf-8"))
    v4_err = json.loads((RESULTS / "v4_error_breakdown.json").read_text(encoding="utf-8"))
    c3 = json.loads((RESULTS / "phase_c_3queen_contention.json").read_text(encoding="utf-8"))
    trust_exp = json.loads((RESULTS / "trust_honesty_experiment.json").read_text(encoding="utf-8"))
    so_res = run_sales_ops_queen()
    mk_res = run_marketing_ops_queen()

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

    c3_rows = "\n".join(
        f"| `{m}` | {c3['summary'][m]['cost']['mean']:.4f} {c3['summary'][m]['cost']['ci95']} | {c3['summary'][m]['lateness']['mean']:.4f} {c3['summary'][m]['lateness']['ci95']} | {c3['nash_beats_both_cost_and_lateness'].get(m, '—')} |"
        for m in ("nash", "equal", "proportional", "fcfs")
    )

    v5 = last["v5_holdout"]
    v2_t = last["v2_allowlist_tradeoff"]
    v4_t = last["v4_allowlist_tradeoff"]
    pd_eq = mc["paired_diff_nash_minus_equal"]
    r40 = trust_exp["round_40_summary"]

    readme = f"""# SynapseOS v4.3 — AI Workforce Operating System (Phases A–D)

**Scope:** 7 department Queens defined; 3 live (Back Office, Sales Ops, Marketing Swarm — 9 playbooks), 4 planned.

**Architecture:** See [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md) (one-page overview), [AGENTS.md](./AGENTS.md), and [docs/synapseos_v4_3_master_report.md](./docs/synapseos_v4_3_master_report.md).

**Guardrails:** DB-enforced `CHECK (autonomy_level = 'human-assisted')`, deterministic `$0.00` allow-list fail-closed `toolbox/` scripts, weighted Nash Bargaining budget allocation, Approval-Rate + Bid-Honesty EMA Trust, HMAC-SHA256 + 30s in-memory nonce federation, and the 2D/3D Operator Console.

## Screenshots

| Back Office Swarm Console | 3D Multi-Room Office | Benchmarks & Proof |
| :---: | :---: | :---: |
| ![Back Office Console](./docs/screenshots/console.png) | ![3D Multi-Room Office](./docs/screenshots/office3d.png) | ![Benchmarks & Proof](./docs/screenshots/benchmarks.png) |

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

### 2. Allow-List Trade-Off & v5 Hold-Out (`v4_error_breakdown.json`: {v4_err['confident_wrong_toolbox']} confident-wrong toolbox, {v4_err['llm_errors']} LLM errors, `seed=42`)
Note: Reported `final_accuracy` is **pre-human-approval** (post-review accuracy after human sign-off is not measured). LLM accuracy on escalated rows is **44% on `v2` (`0.4375`) and `v4` (`0.44`)**.

| Dataset | Total | Escalated | False-Esc (Clean) | Confident-Wrong Toolbox | Escalation Recall (Novel) | LLM Acc (Escalated) | Pre-Approval Final Acc |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `v2` (30% ambiguous) | {v2_t['total']} | {v2_t['escalated']} | {v2_t['false_escalation_rate_on_clean']} | {v2_t['confident_wrong_toolbox']} | — | {v2_t['llm_accuracy_on_escalated']} | {v2_t['final_accuracy']} |
| `v4` (hold-out) | {v4_t['total']} | {v4_t['escalated']} | {v4_t['false_escalation_rate_on_clean']} | {v4_t['confident_wrong_toolbox']} | {v4_t['escalation_recall_on_novel']} | {v4_t['llm_accuracy_on_escalated']} | {v4_t['final_accuracy']} |
| `v5` (hold-out, unseen) | {v5['total']} | {v5['escalated']} | {v5['false_escalation_rate_on_clean']} | {v5['confident_wrong_toolbox']} | {v5['escalation_recall_on_novel']} | {v5['llm_accuracy_on_escalated']} | {v5['final_accuracy']} |

### 3. Stability Lab (`F_max={st_uncapped['f_max']}` vs Demand `{st_uncapped['total_demand']}`)
| Gain | Uncapped (`stability_retest.json`) | Capped `k_eff <= {st_capped['cap_k_effective']}` (`stability_retest_capped.json`) |
| --- | --- | --- |
{st_rows}

### 4. Allocator {mc['instances']}-Instance 5-Queen Monte Carlo (`seed={mc['seed']}`)
Statistically lower mean cost and lateness than equal split on paired differences (`95%` CI strictly below zero: cost `{pd_eq['cost']['mean']:.4f}` `{pd_eq['cost']['ci95']}`, lateness `{pd_eq['lateness']['mean']:.4f}` `{pd_eq['lateness']['ci95']}`), while trading off one metric against the other on individual instances; outperforms FCFS (`100%`) and usually proportional (`83%`).

| Method | Cost Mean & 95% CI | Lateness Mean & 95% CI | Fraction Nash Beats Both |
| --- | --- | --- | --- |
{mc_rows}

### 4b. Bid-Honesty EMA Experiment (Round 40, `seed={trust_exp['seed']}`, `F_max={trust_exp['f_max']}`, 2x Inflator Queen A)
| Condition | Queen A `R_honesty` | Queen A `V_eff` | Queen A Share | Queen B Share | Queen C Share | Inflator Delta (ON - OFF) |
| --- | --- | --- | --- | --- | --- | --- |
| Honesty EMA OFF | {r40['honesty_off']['r_honesty']['queen_a_inflator']:.6f} | {r40['honesty_off']['v_eff']['queen_a_inflator']:.2f} | {r40['honesty_off']['allocations']['queen_a_inflator']:.4f} | {r40['honesty_off']['allocations']['queen_b_honest']:.4f} | {r40['honesty_off']['allocations']['queen_c_honest']:.4f} | — |
| Honesty EMA ON | {r40['honesty_on']['r_honesty']['queen_a_inflator']:.6f} | {r40['honesty_on']['v_eff']['queen_a_inflator']:.2f} | {r40['honesty_on']['allocations']['queen_a_inflator']:.4f} | {r40['honesty_on']['allocations']['queen_b_honest']:.4f} | {r40['honesty_on']['allocations']['queen_c_honest']:.4f} | `{r40['inflator_share_delta_on_minus_off']:.4f}` |

### 5. Phase-C Live 3-Queen Contention (`{c3['instances']}` Instances, `seed={c3['seed']}`, `F_max={c3['f_max']}`)
Note: Equal split has a **zero-width cost CI (`10.0833` constant)**, making that cost comparison degenerate; the real difference there is **lateness (`5.91` vs. `9.26`)**.

| Method | Cost Mean & 95% CI | Lateness Mean & 95% CI | Fraction Nash Beats Both |
| --- | --- | --- | --- |
{c3_rows}

### 6. Phase-C Sales Ops & Marketing Swarm Hold-Out Results (`seed=42`)
Note: Sales Ops and Marketing show `$0.00` LLM cost because **no LLM ran on those escalations**—these rows measure **routing safety (`0` confident-wrong)**, not post-escalation task accuracy.

| Queen | Auto-Decided (V1) | Escalated (V1) | V1 Confident-Wrong | Hold-Out Confident-Wrong | Hold-Out Escalation Recall | LLM Cost |
| --- | --- | --- | --- | --- | --- | --- |
| `sales_ops` | {so_res['auto_decided']} | {so_res['escalated_count']} | {so_res['v1_confident_wrong']} | {so_res['holdout_confident_wrong']} | {so_res['holdout_escalation_recall']} | ${so_res['llm_cost_usd']:.2f} |
| `marketing_ops` | {mk_res['auto_decided']} | {mk_res['escalated_count']} | {mk_res['v1_confident_wrong']} | {mk_res['holdout_confident_wrong']} | {mk_res['holdout_escalation_recall']} | ${mk_res['llm_cost_usd']:.2f} |

## Limitations
- **Synthetic benchmarks & seeds:** All Phase-A/C benchmarks (`v1`–`v5`, Sales/Marketing V1 & Holdout) use generated synthetic records (`seed=2026` for the 5-queen Allocator MC; `seed=42` for the other runs).
- **No real SMB production dataset yet:** External dollar-savings claims are withheld until validated on a real/friendly-pilot SMB dataset.
- **Pre-human-approval accuracy:** Reported `final_accuracy` (`0.82` on `v2`, `0.72` on `v4`, `0.90` on `v5`) is pre-human-approval; post-review accuracy after human sign-off is not measured. LLM accuracy on escalated rows is **44% (`v2`, `v4`)**.
- **Single-run LLM metrics (`n=1`):** Live Groq baseline and ablation runs in the tables above are single runs (`n=1`).
- **Groq list-price estimates:** Every LLM USD figure is a list-price estimate computed from token counts and `.env` list prices (`FRONTIER_MODEL` = largest Groq model, not a frontier proprietary model).
- **Bid-Honesty EMA scope:** Tested on a **single seed (`seed=42`) with a constant 2x inflator**; honest Queens with noisy actuals and adaptive inflators are untested.
- **Virtual allocator units:** Nash Bargaining simulations use virtual capacity (`F_max`) and workload units (`W_i`) rather than live multi-tenant billing telemetry.
- **Post-hoc gain cap (`k_effective <= 1.0`):** Added after the uncapped Stability Lab run failed at `K=8.0` (`tail_spread=0.103313`), on a single fixed-trace simulation.
- **HMAC federation (not asymmetric):** Inter-Queen envelopes and `0-Login` webhooks use shared-secret HMAC-SHA256 with a 30s timestamp + nonce cache; the 30-second nonce replay cache is in-memory and resets on process restart; asymmetric ECDSA signing is deferred.
- **4 Queens planned only:** 3 Queens (`back_office`, `sales_ops`, `marketing_ops`) are wired live; the remaining 4 Queens in the UI are explicitly labeled `PLANNED · NO LIVE TELEMETRY` / `PLANNED / ILLUSTRATIVE NUMBERS`.

## Setup & Running Without an API Key

1. **Install dependencies & configure `.env`:**
   ```bash
   pip install -r requirements.txt
   npm --prefix frontend install
   cp .env.example .env
   # Replace FEDERATION_SECRET=change-me-in-production with a non-placeholder secret
   ```
2. **Launch the full 2D + 3D Operator Console:**
   - Windows PowerShell: `.\\scripts\\start_demo.ps1`
   - macOS / Linux: `./scripts/start_demo.sh`
3. **What runs WITHOUT `GROQ_API_KEY` vs. what requires it (no LLM mock mode):**
   - **Runs without `GROQ_API_KEY`:** Full deterministic `$0.00` `toolbox/` pipeline (all 3 live Queens), PDF/CSV ingestion (`POST /api/finance/ingest`), 2D & 3D Operator Console, Approval Queue & `PLAYBOOK.md` diffs, `python -m src.cli status --morning`, all `49` `pytest` tests, all `9` Playwright E2E tests, 300-run Allocator MC, Stability Lab, and Bid-Honesty EMA experiment.
   - **Requires `GROQ_API_KEY`:** Live LLM escalation calls and re-running `benchmarks/run_baseline.py` or `benchmarks/run_ablation_v2.py`.

## Verification Commands

```bash
pytest -v
python scripts/doctor.py
python -m src.cli status --morning
npm --prefix frontend run build
npx --prefix frontend playwright test --config=frontend/playwright.config.ts
```

See [AGENTS.md](./AGENTS.md) and [docs/synapseos_v4_3_master_report.md](./docs/synapseos_v4_3_master_report.md).
"""
    Path("README.md").write_text(readme, encoding="utf-8")
    print(readme)


if __name__ == "__main__":
    main()
