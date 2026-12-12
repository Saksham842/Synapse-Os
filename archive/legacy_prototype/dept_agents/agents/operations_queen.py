"""
SynapseOS Operations Queen — Autonomous Infrastructure & Workflow Orchestrator.

Workers:
1. Compute Balancer: Evaluates cluster task loads and schedules rebalancing.
2. Cache Coordinator: Determines LRU and embedding cache eviction plan.
3. Latency Sentinel: Evaluates API latency percentiles and flags SLA breaches.
"""

import time
import json
import asyncio
import logging
from typing import Dict, Any, List, Optional
from app.llm_client import llm_client
from app.reputation import get_reputation, update_reputation

logger = logging.getLogger("synapseos.dept_agents.operations")


class OperationsQueen:
    def __init__(self):
        self.department_name = "Operations"
        self.last_run_mode: str = "mock"
        self.last_run_telemetry: Optional[Dict[str, Any]] = None

    def get_pre_bid(
        self,
        cluster_id: str = "us-east-swarm-prod-01",
        task_count: int = 15,
        deadline_s: float = 1.1,
    ) -> Dict[str, Any]:
        """Phase 1: Returns bidding telemetry without LLM calls."""
        claimed_V = 8.5
        allocator_W = 28.0
        allocator_D = max(0.9, min(2.0, float(deadline_s)))
        tokens_est = 2200.0
        rep_before = get_reputation(self.department_name)

        return {
            "name": self.department_name,
            "department": self.department_name,
            "V": claimed_V,
            "W": allocator_W,
            "D": allocator_D,
            "reputation_before": rep_before,
            "metadata": {
                "cluster_id": cluster_id,
                "task_count": task_count,
                "claimed_token_budget": tokens_est,
            }
        }

    async def execute(self, pre_bid: Dict[str, Any], f_i_granted: float) -> Dict[str, Any]:
        """Phase 2: Executes Compute Balancer, Cache Coordinator, Latency Sentinel."""
        start_wall_clock = time.time()
        claimed_tokens = pre_bid.get("metadata", {}).get("claimed_token_budget", 2200.0)

        # Pacing delay
        if f_i_granted < 6.0:
            pacing_delay_s = round(max(0.01, (8.0 - f_i_granted) * 0.05), 3)
        elif f_i_granted < 8.5:
            pacing_delay_s = round(max(0.005, (8.5 - f_i_granted) * 0.02), 3)
        else:
            pacing_delay_s = 0.001

        total_tokens_used = 0
        step_modes: List[str] = []
        worker_outputs: List[Dict[str, Any]] = []

        # -------------------------------------------------------------
        # WORKER 1: Compute Balancer
        # -------------------------------------------------------------
        fake_task_loads = [
            {"service": "ingestion_stream", "load_pct": 89},
            {"service": "embedding_indexer", "load_pct": 94},
            {"service": "query_serving", "load_pct": 42},
        ]
        bal_prompt = (
            f"As Compute Balancer, given current cluster task loads: {json.dumps(fake_task_loads)}, "
            f"decide an optimal rebalancing plan. Output strict JSON with keys: 'action', 'shift', 'projected_headroom_pct', 'status'."
        )
        bal_res = await llm_client.generate(
            prompt=bal_prompt,
            system_prompt="You are a distributed systems compute balancer. Output strict JSON."
        )
        tokens_1 = bal_res.get("tokens_used", 260)
        total_tokens_used += tokens_1
        step_modes.append(bal_res.get("mode", "mock"))

        balancer_data = {}
        try:
            clean = bal_res.get("text", "").strip()
            if clean.startswith("```"):
                clean = clean.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            balancer_data = json.loads(clean)
        except Exception:
            balancer_data = {"action": "rebalance_clusters", "shift": "Migrated 25% compute quota", "status": "balanced"}

        worker_outputs.append({
            "worker_name": "Compute Balancer",
            "output_text": json.dumps(balancer_data),
            "tokens": tokens_1,
        })

        if pacing_delay_s > 0:
            await asyncio.sleep(pacing_delay_s)

        # -------------------------------------------------------------
        # WORKER 2: Cache Coordinator
        # -------------------------------------------------------------
        fake_cache_state = {"lru_entries": 48000, "utilization_pct": 96.2, "target_freed_mb": 512}
        cache_prompt = (
            f"As Cache Coordinator, given current cache state: {json.dumps(fake_cache_state)}, "
            f"decide what to evict. Output strict JSON with keys: 'eviction_target', 'freed_mb', 'hit_rate_projection', 'status'."
        )
        cache_res = await llm_client.generate(
            prompt=cache_prompt,
            system_prompt="You are a distributed cache eviction coordinator. Output strict JSON."
        )
        tokens_2 = cache_res.get("tokens_used", 230)
        total_tokens_used += tokens_2
        step_modes.append(cache_res.get("mode", "mock"))

        cache_data = {}
        try:
            clean_c = cache_res.get("text", "").strip()
            if clean_c.startswith("```"):
                clean_c = clean_c.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            cache_data = json.loads(clean_c)
        except Exception:
            cache_data = {"eviction_target": "lru_session_embeddings", "freed_mb": 512, "status": "cache_optimized"}

        worker_outputs.append({
            "worker_name": "Cache Coordinator",
            "output_text": json.dumps(cache_data),
            "tokens": tokens_2,
        })

        if pacing_delay_s > 0:
            await asyncio.sleep(pacing_delay_s)

        # -------------------------------------------------------------
        # WORKER 3: Latency Sentinel
        # -------------------------------------------------------------
        fake_endpoints = [
            {"endpoint": "/api/v1/inference_stream", "latency_ms": 680, "sla_ms": 500},
            {"endpoint": "/api/v1/reputation/score", "latency_ms": 42, "sla_ms": 100},
            {"endpoint": "/api/v1/nash/allocate", "latency_ms": 115, "sla_ms": 250},
        ]
        sent_prompt = (
            f"As Latency Sentinel, evaluate endpoint response times against SLA: {json.dumps(fake_endpoints)}. "
            f"Flag any breaches. Output strict JSON with keys: 'breaches', 'compliant_endpoints_count', 'system_status'."
        )
        sent_res = await llm_client.generate(
            prompt=sent_prompt,
            system_prompt="You are a high-concurrency latency sentinel. Output strict JSON."
        )
        tokens_3 = sent_res.get("tokens_used", 270)
        total_tokens_used += tokens_3
        step_modes.append(sent_res.get("mode", "mock"))

        sentinel_data = {}
        try:
            clean_s = sent_res.get("text", "").strip()
            if clean_s.startswith("```"):
                clean_s = clean_s.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            sentinel_data = json.loads(clean_s)
        except Exception:
            sentinel_data = {
                "breaches": [{"endpoint": "/api/v1/inference_stream", "observed_ms": 680, "sla_ms": 500}],
                "system_status": "sla_warning_flagged"
            }

        worker_outputs.append({
            "worker_name": "Latency Sentinel",
            "output_text": json.dumps(sentinel_data),
            "tokens": tokens_3,
        })

        # -------------------------------------------------------------
        # Reputation Update & Return
        # -------------------------------------------------------------
        rep_before = pre_bid.get("reputation_before", 1.0)
        rep_after = update_reputation(
            queen_name=self.department_name,
            claimed_value=claimed_tokens,
            actual_value=float(total_tokens_used),
        )

        overall_mode = "live" if all(m == "live" for m in step_modes) else "mock"
        elapsed_s = round(time.time() - start_wall_clock, 3)

        result = {
            "department": self.department_name,
            "mode": overall_mode,
            "f_i_granted": round(f_i_granted, 3),
            "tokens_actual": total_tokens_used,
            "W_i_actual": float(total_tokens_used),
            "reputation_before": round(rep_before, 3),
            "reputation_after": round(rep_after, 3),
            "elapsed_seconds": elapsed_s,
            "workers": {
                "compute_balancer": balancer_data,
                "cache_coordinator": cache_data,
                "latency_sentinel": sentinel_data,
            },
            "worker_outputs": worker_outputs,
        }

        self.last_run_mode = overall_mode
        self.last_run_telemetry = result
        return result


operations_queen = OperationsQueen()
