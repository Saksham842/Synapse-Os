# Stage 2 Ablation Report (`SYNTHETIC_BENCHMARK_100`)

| Rung | Status | USD | Tokens | Latency (s) | Accuracy |
| --- | --- | --- | --- | --- | --- |
| Unthrottled Frontier Baseline | `blocked_missing_api_key` | $0.0000 | 0 | 0.00 | N/A (blocked) |
| + toolbox/ ($0.00 deterministic) | `completed` | $0.0000 | 0 | 0.02 | 1.0000 |
| + Model-tier routing (Flash vs Pro) | `completed_null_delta` | $0.0000 | 0 | 0.02 | 1.0000 |
| + Optional LLMLingua-2 (skipped/off) | `skipped_flag_off` | $0.0000 | 0 | 0.02 | 1.0000 |
| + Nash Allocator ON (F_max=25.0) | `completed` | $0.0000 | 0 | 0.03 | 1.0000 |
