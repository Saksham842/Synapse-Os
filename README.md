# SynapseOS v4.3 — AI Workforce Operating System (Phases A–D)

**Scope:** 7 department Queens defined; 3 live (Back Office, Sales Ops, Marketing Swarm — 9 playbooks), 4 planned.

**Guardrails:** DB-enforced `CHECK (autonomy_level = 'human-assisted')`, deterministic `$0.00` allow-list fail-closed `toolbox/` scripts, Nash Bargaining budget allocation, Approval-Rate + Bid-Honesty EMA Trust, HMAC-SHA256 + 30s nonce federation, and the 2D/3D Operator Console.

## LLM Provider & Cost Accounting (Phase-A)
- **Provider:** Groq OpenAI-compatible API (`https://api.groq.com/openai/v1`) via `GROQ_API_KEY` in `.env`.
- **Baseline Definition:** Baseline = largest Groq model configured in `.env` (`FRONTIER_MODEL`), **not** a frontier proprietary model.
- **Cost Accounting:** Every LLM USD figure is a **list-price estimate** computed from actual token counts using `.env` list prices (`FRONTIER_PRICE_IN_PER_M` / `FRONTIER_PRICE_OUT_PER_M`, `CHEAP_PRICE_IN_PER_M` / `CHEAP_PRICE_OUT_PER_M`).
- **Embeddings:** Removed from Phase-A (deferred to Phase-B/C).

## Programmatic Benchmark Results (from `benchmarks/results/*.json`)

### 1. v2 5-Rung Ablation (`SYNTHETIC_BENCHMARK_V2_100`)
| Rung | Status | USD (list-price estimate) | Tokens | Latency (s) | Accuracy |
| --- | --- | --- | --- | --- | --- |
| Fair Unthrottled Largest Groq Baseline (openai/gpt-oss-120b) | `completed` | $0.029149 | 125528 | 504.526 | 0.8700 |
| + toolbox/ ($0.00 on 70 rows, LLM on 30 escalated) | `completed` | $0.009363 | 39406 | 128.352 | 0.8200 |
| + Model-tier routing (openai/gpt-oss-20b vs openai/gpt-oss-120b) | `completed` | $0.008183 | 40105 | 101.993 | 0.8200 |
| + Prose compression (12 memos compacted, bypass guarded) | `completed` | $0.008526 | 40693 | 97.596 | 0.8200 |
| + Nash Allocator ON vs OFF (2-load contention F_max=55 vs 152) | `completed` | $0.008526 | 40693 | 97.596 | 0.8200 |

### 2. Allow-List Trade-Off & v5 Hold-Out (`v4_error_breakdown.json`: 0 confident-wrong toolbox, 14 LLM errors)
| Dataset | Total | Escalated | False-Esc (Clean) | Confident-Wrong Toolbox | Escalation Recall (Novel) | LLM Acc (Escalated) | Final Accuracy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `v2` (30% ambiguous) | 100 | 32 | 0.0286 | 0 | — | 0.4375 | 0.82 |
| `v4` (hold-out) | 50 | 25 | 0.0 | 0 | 1.0 | 0.44 | 0.72 |
| `v5` (hold-out, unseen) | 50 | 25 | 0.0 | 0 | 1.0 | 0.8 | 0.9 |

### 3. Stability Lab (`F_max=55.0` vs Demand `152.0`)
| Gain | Uncapped (`stability_retest.json`) | Capped `k_eff <= 1.0` (`stability_retest_capped.json`) |
| --- | --- | --- |
| `K=0.5` | PASS (`spread=0.006458`) | PASS (`spread=0.006458`) |
| `K=3.0` | PASS (`spread=0.038743`) | PASS (`spread=0.03569`) |
| `K=8.0` | FAIL (`spread=0.103313`) | PASS (`spread=0.03569`) |

### 4. Allocator 300-Instance 5-Queen Monte Carlo (`seed=2026`)
Outperforms FCFS (`100%`) and usually proportional (`83%`); comparable to equal split (paired diff `nash - equal`: cost `-0.3681` `[-0.5231, -0.213]`, lateness `-0.4745` `[-0.5818, -0.3672]`).

| Method | Cost Mean & 95% CI | Lateness Mean & 95% CI | Fraction Nash Beats Both |
| --- | --- | --- | --- |
| `nash` | 5.4039 [5.0782, 5.7297] | 7.6320 [6.8763, 8.3878] | — |
| `equal` | 5.8163 [5.4267, 6.2058] | 8.4308 [7.6878, 9.1737] | 0.1867 |
| `proportional` | 6.4753 [6.0372, 6.9133] | 7.9735 [7.2066, 8.7405] | 0.83 |
| `fcfs` | 13.6078 [12.7259, 14.4897] | 46.6042 [44.9581, 48.2502] | 1.0 |

### 4b. Bid-Honesty EMA Experiment (Round 40, `F_max=55.0`, 2x Inflator Queen A)
| Condition | Queen A `R_honesty` | Queen A `V_eff` | Queen A Share | Queen B Share | Queen C Share | Inflator Delta (ON - OFF) |
| --- | --- | --- | --- | --- | --- | --- |
| Honesty EMA OFF | 1.000000 | 100.00 | 20.8187 | 17.0910 | 17.0903 | — |
| Honesty EMA ON | 0.508212 | 50.82 | 18.3927 | 18.3038 | 18.3035 | `-2.4260` |

### 5. Phase-C Live 3-Queen Contention (`300` Instances, `F_max=55.0`)
| Method | Cost Mean & 95% CI | Lateness Mean & 95% CI | Fraction Nash Beats Both |
| --- | --- | --- | --- |
| `nash` | 10.0816 [10.0172, 10.1459] | 5.9053 [5.2649, 6.5457] | — |
| `equal` | 10.0833 [10.0833, 10.0833] | 9.2562 [8.6662, 9.8462] | 0.1433 |
| `proportional` | 10.4503 [10.4108, 10.4898] | 6.2758 [5.6232, 6.9284] | 0.7467 |
| `fcfs` | 10.9220 [10.7827, 11.0613] | 13.1205 [11.269, 14.9721] | 0.7433 |

### 6. Phase-C Sales Ops & Marketing Swarm Hold-Out Results
| Queen | Auto-Decided (V1) | Escalated (V1) | V1 Confident-Wrong | Hold-Out Confident-Wrong | Hold-Out Escalation Recall | LLM Cost |
| --- | --- | --- | --- | --- | --- | --- |
| `sales_ops` | 48 | 12 | 0 | 0 | 1.0 | $0.00 |
| `marketing_ops` | 48 | 12 | 0 | 0 | 1.0 | $0.00 |

## Limitations
- **Synthetic benchmarks:** All Phase-A/C benchmarks (`v1`–`v5`, Sales/Marketing V1 & Holdout) use generated synthetic records.
- **No real SMB production dataset yet:** External dollar-savings claims are withheld until validated on a real/friendly-pilot SMB dataset.
- **Single-run LLM metrics (`n=1`):** Live Groq baseline and ablation runs in the tables above are single runs (`n=1`).
- **Groq list-price estimates:** Every LLM USD figure is a list-price estimate computed from token counts and `.env` list prices (`FRONTIER_MODEL` = largest Groq model, not a frontier proprietary model).
- **Virtual allocator units:** Nash Bargaining simulations use virtual capacity (`F_max`) and workload units (`W_i`) rather than live multi-tenant billing telemetry.
- **Post-hoc gain cap (`k_effective <= 1.0`):** Added after the uncapped Stability Lab run failed at `K=8.0` (`tail_spread=0.103313`).
- **HMAC federation (not asymmetric):** Inter-Queen envelopes and `0-Login` webhooks use shared-secret HMAC-SHA256 with a 30s timestamp + nonce cache; the 30-second nonce replay cache is in-memory and resets on process restart; asymmetric ECDSA signing is deferred.
- **4 Queens planned only:** 3 Queens (`back_office`, `sales_ops`, `marketing_ops`) are wired live; the remaining 4 Queens in the UI are explicitly labeled `PLANNED · NO LIVE TELEMETRY` / `PLANNED / ILLUSTRATIVE NUMBERS`.

## Quickstart & Verification

```powershell
.\scripts\start_demo.ps1
pytest -v
python -m src.cli status --morning
```

Additional benchmark & health checks:

```bash
python scripts/doctor.py
python -m benchmarks.run_baseline --limit 5
python -m benchmarks.run_baseline
python -m benchmarks.run_ablation_v2
```

See [AGENTS.md](./AGENTS.md) and [docs/synapseos_v4_3_master_report.md](./docs/synapseos_v4_3_master_report.md).
