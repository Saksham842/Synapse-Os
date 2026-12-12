# Stage 2 v2 Ablation Report (`SYNTHETIC_BENCHMARK_V2_100` — 30% Ambiguous)

> **Note:** Fair baseline = largest Groq model (`FRONTIER_MODEL`) given identical written `RULES`. All USD costs are **list-price estimates**.

| Rung | Status | USD (list-price estimate) | Tokens | Latency (s) | Accuracy |
| --- | --- | --- | --- | --- | --- |
| Fair Unthrottled Largest Groq Baseline (openai/gpt-oss-120b) | `completed` | $0.029149 | 125528 | 504.526 | 0.8700 |
| + toolbox/ ($0.00 on 70 rows, LLM on 30 escalated) | `completed` | $0.009363 | 39406 | 128.352 | 0.8200 |
| + Model-tier routing (openai/gpt-oss-20b vs openai/gpt-oss-120b) | `completed` | $0.008183 | 40105 | 101.993 | 0.8200 |
| + Prose compression (12 memos compacted, bypass guarded) | `completed` | $0.008526 | 40693 | 97.596 | 0.8200 |
| + Nash Allocator ON vs OFF (2-load contention F_max=55 vs 152) | `completed` | $0.008526 | 40693 | 97.596 | 0.8200 |
