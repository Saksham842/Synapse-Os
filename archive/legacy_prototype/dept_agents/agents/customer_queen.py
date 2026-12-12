"""
SynapseOS Customer Queen — Autonomous Customer Success & Retention Orchestrator.

Workers:
1. Sentiment Radar: Classifies and scores customer support ticket sentiment.
2. Retention Agent: Formulates retention offers for dissatisfied or high-churn accounts.
3. Resolution Synthesizer: Writes cohesive issue diagnosis and resolution briefs.
"""

import time
import json
import asyncio
import logging
from typing import Dict, Any, List, Optional
from app.llm_client import llm_client
from app.reputation import get_reputation, update_reputation

logger = logging.getLogger("synapseos.dept_agents.customer")


class CustomerQueen:
    def __init__(self):
        self.department_name = "Customer"
        self.last_run_mode: str = "mock"
        self.last_run_telemetry: Optional[Dict[str, Any]] = None

    def get_pre_bid(
        self,
        ticket_id: str = "TCK-8819",
        priority: str = "high",
        deadline_s: float = 2.4,
    ) -> Dict[str, Any]:
        """Phase 1: Returns bidding telemetry without LLM calls."""
        claimed_V = 3.8
        allocator_W = 18.0
        allocator_D = max(1.5, min(3.0, float(deadline_s)))
        tokens_est = 1800.0
        rep_before = get_reputation(self.department_name)

        return {
            "name": self.department_name,
            "department": self.department_name,
            "V": claimed_V,
            "W": allocator_W,
            "D": allocator_D,
            "reputation_before": rep_before,
            "metadata": {
                "ticket_id": ticket_id,
                "priority": priority,
                "claimed_token_budget": tokens_est,
            }
        }

    async def execute(self, pre_bid: Dict[str, Any], f_i_granted: float) -> Dict[str, Any]:
        """Phase 2: Executes Sentiment Radar, Retention Agent, Resolution Synthesizer."""
        start_wall_clock = time.time()
        claimed_tokens = pre_bid.get("metadata", {}).get("claimed_token_budget", 1800.0)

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

        fake_ticket = {
            "ticket_id": "TCK-8819",
            "customer": "Kinetix Cloud",
            "message": "Our lead generation workers experienced unexpected throttling delays during our enterprise blitz.",
        }

        # -------------------------------------------------------------
        # WORKER 1: Sentiment Radar
        # -------------------------------------------------------------
        sent_prompt = (
            f"As Sentiment Radar, evaluate support ticket sentiment: {json.dumps(fake_ticket)}. "
            f"Output strict JSON with keys: 'sentiment', 'score', 'urgency', 'category', 'key_complaint'."
        )
        sent_res = await llm_client.generate(
            prompt=sent_prompt,
            system_prompt="You are a customer sentiment radar analyst. Output strict JSON."
        )
        tokens_1 = sent_res.get("tokens_used", 240)
        total_tokens_used += tokens_1
        step_modes.append(sent_res.get("mode", "mock"))

        sentiment_data = {}
        try:
            clean = sent_res.get("text", "").strip()
            if clean.startswith("```"):
                clean = clean.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            sentiment_data = json.loads(clean)
        except Exception:
            sentiment_data = {
                "sentiment": "negative",
                "score": -0.74,
                "urgency": "high",
                "key_complaint": "Outreach worker was throttled during critical sales pipeline push."
            }

        worker_outputs.append({
            "worker_name": "Sentiment Radar",
            "output_text": json.dumps(sentiment_data),
            "tokens": tokens_1,
        })

        if pacing_delay_s > 0:
            await asyncio.sleep(pacing_delay_s)

        # -------------------------------------------------------------
        # WORKER 2: Retention Agent
        # -------------------------------------------------------------
        ret_prompt = (
            f"As Retention Agent, review negative sentiment: {json.dumps(sentiment_data)} "
            f"and draft a retention offer. Output strict JSON with keys: 'retention_offer', 'estimated_retention_lift', 'status'."
        )
        ret_res = await llm_client.generate(
            prompt=ret_prompt,
            system_prompt="You are an enterprise retention specialist. Output strict JSON."
        )
        tokens_2 = ret_res.get("tokens_used", 270)
        total_tokens_used += tokens_2
        step_modes.append(ret_res.get("mode", "mock"))

        retention_data = {}
        try:
            clean_r = ret_res.get("text", "").strip()
            if clean_r.startswith("```"):
                clean_r = clean_r.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            retention_data = json.loads(clean_r)
        except Exception:
            retention_data = {
                "retention_offer": "Provide 30 days of priority CPU bandwidth quota.",
                "estimated_retention_lift": 0.82,
                "status": "offer_drafted"
            }

        worker_outputs.append({
            "worker_name": "Retention Agent",
            "output_text": json.dumps(retention_data),
            "tokens": tokens_2,
        })

        if pacing_delay_s > 0:
            await asyncio.sleep(pacing_delay_s)

        # -------------------------------------------------------------
        # WORKER 3: Resolution Synthesizer
        # -------------------------------------------------------------
        res_prompt = (
            f"As Resolution Synthesizer, summarize ticket resolution: sentiment={json.dumps(sentiment_data)}, "
            f"offer={json.dumps(retention_data)}. Output strict JSON with keys: 'resolution_summary', 'status'."
        )
        res_res = await llm_client.generate(
            prompt=res_prompt,
            system_prompt="You are a customer success resolution synthesizer. Output strict JSON."
        )
        tokens_3 = res_res.get("tokens_used", 310)
        total_tokens_used += tokens_3
        step_modes.append(res_res.get("mode", "mock"))

        resolution_data = {}
        try:
            clean_s = res_res.get("text", "").strip()
            if clean_s.startswith("```"):
                clean_s = clean_s.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            resolution_data = json.loads(clean_s)
        except Exception:
            resolution_data = {
                "resolution_summary": "Pacing delay diagnosed as Nash Bargaining throttling under low F_max; granted priority reservation.",
                "status": "resolved"
            }

        worker_outputs.append({
            "worker_name": "Resolution Synthesizer",
            "output_text": json.dumps(resolution_data),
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
                "sentiment_radar": sentiment_data,
                "retention_agent": retention_data,
                "resolution_synthesizer": resolution_data,
            },
            "worker_outputs": worker_outputs,
        }

        self.last_run_mode = overall_mode
        self.last_run_telemetry = result
        return result


customer_queen = CustomerQueen()
