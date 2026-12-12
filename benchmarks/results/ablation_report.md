# Stage 2 Ablation Report (`SYNTHETIC_BENCHMARK_100`)

> **Note:** Baseline = largest Groq model (`FRONTIER_MODEL` from `.env`). All USD costs are **list-price estimates** from token counts.

| Rung | Status | USD (list-price estimate) | Tokens | Latency (s) | Accuracy |
| --- | --- | --- | --- | --- | --- |
| Unthrottled Largest Groq Baseline (openai/gpt-oss-120b) | `completed` | $0.017911 | 48951 | 316.6910 | 0.8300 |
| + toolbox/ ($0.00 deterministic) | `completed` | $0.000000 | 0 | 0.0379 | 1.0000 |
| + Model-tier routing (CHEAP_MODEL vs FRONTIER_MODEL) | `completed_null_delta` | $0.000000 | 0 | 0.0379 | 1.0000 |
| + Optional LLMLingua-2 (skipped/off) | `skipped_flag_off` | $0.000000 | 0 | 0.0379 | 1.0000 |
| + Nash Allocator ON (F_max=25.0) | `completed` | $0.000000 | 0 | 0.0661 | 1.0000 |
