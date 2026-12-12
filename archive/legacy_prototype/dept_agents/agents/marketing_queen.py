"""
SynapseOS Marketing Queen — Autonomous Marketing Campaign Orchestrator.

Workers:
1. Audience Modeler: Segments target ICP into distinct cohorts.
2. Copy Matrix Generator: Produces targeted copy variants across channels.
3. Channel Allocator (new): Selects optimal channel per cohort with reasoning.
"""

import time
import json
import asyncio
import logging
from typing import Dict, Any, List, Optional
from app.llm_client import llm_client
from app.reputation import get_reputation, update_reputation

logger = logging.getLogger("synapseos.dept_agents.marketing")


class MarketingQueen:
    def __init__(self):
        self.department_name = "Marketing"
        self.last_run_mode: str = "mock"
        self.last_run_telemetry: Optional[Dict[str, Any]] = None

    def get_pre_bid(
        self,
        campaign_name: str = "Q4 Agentic Compute Leadership Campaign",
        target_market: str = "Enterprise AI Engineering & Operations",
        num_segments: int = 3,
        deadline_s: float = 1.6,
    ) -> Dict[str, Any]:
        """
        Phase 1: Returns bidding telemetry without LLM calls.
        """
        num_segments = max(1, min(5, int(num_segments)))
        claimed_V = 7.5
        allocator_W = float(num_segments * 10.0)
        allocator_D = max(1.0, min(2.5, float(deadline_s)))
        tokens_est = float(num_segments * 850)
        rep_before = get_reputation(self.department_name)

        return {
            "name": self.department_name,
            "department": self.department_name,
            "V": claimed_V,
            "W": allocator_W,
            "D": allocator_D,
            "reputation_before": rep_before,
            "metadata": {
                "campaign_name": campaign_name,
                "target_market": target_market,
                "num_segments": num_segments,
                "claimed_token_budget": tokens_est,
            }
        }

    async def execute(self, pre_bid: Dict[str, Any], f_i_granted: float) -> Dict[str, Any]:
        """
        Phase 2: Runs Audience Modeler, Copy Matrix Generator, Channel Allocator.
        """
        start_wall_clock = time.time()
        meta = pre_bid.get("metadata", {})
        campaign = meta.get("campaign_name", "Q4 Agentic Compute Leadership Campaign")
        target_market = meta.get("target_market", "Enterprise AI Engineering")
        claimed_tokens = meta.get("claimed_token_budget", 2500.0)

        # Pacing delay mapped from f_i_granted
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
        # WORKER 1: Audience Modeler
        # -------------------------------------------------------------
        aud_prompt = (
            f"As Audience Modeler, segment the target market '{target_market}' for campaign '{campaign}' "
            f"into 3 high-impact cohorts. Output strict JSON array with keys: 'segment', 'core_pain', 'channel_preference'."
        )
        aud_res = await llm_client.generate(
            prompt=aud_prompt,
            system_prompt="You are a B2B marketing audience segmentation specialist. Output strict JSON."
        )
        tokens_1 = aud_res.get("tokens_used", 380)
        total_tokens_used += tokens_1
        step_modes.append(aud_res.get("mode", "mock"))

        segments = []
        try:
            clean = aud_res.get("text", "").strip()
            if clean.startswith("```"):
                clean = clean.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            segments = json.loads(clean)
            if not isinstance(segments, list):
                segments = [segments]
        except Exception:
            segments = [
                {"segment": "Growth CTOs", "core_pain": "Agent compute cost inflation", "channel_preference": "email"},
                {"segment": "RevOps Directors", "core_pain": "Pipeline workflow starvation", "channel_preference": "social"},
            ]

        worker_outputs.append({
            "worker_name": "Audience Modeler",
            "output_text": json.dumps(segments),
            "tokens": tokens_1,
        })

        if pacing_delay_s > 0:
            await asyncio.sleep(pacing_delay_s)

        # -------------------------------------------------------------
        # WORKER 2: Copy Matrix Generator
        # -------------------------------------------------------------
        copy_prompt = (
            f"As Copy Matrix Generator, create a copy matrix for cohorts: {json.dumps(segments)}.\n"
            f"Return JSON object with keys: 'email_hook', 'social_snippet', 'search_ad_copy'."
        )
        copy_res = await llm_client.generate(
            prompt=copy_prompt,
            system_prompt="You are an enterprise growth copywriter. Output strict JSON."
        )
        tokens_2 = copy_res.get("tokens_used", 320)
        total_tokens_used += tokens_2
        step_modes.append(copy_res.get("mode", "mock"))

        copy_matrix = {}
        try:
            clean_c = copy_res.get("text", "").strip()
            if clean_c.startswith("```"):
                clean_c = clean_c.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            copy_matrix = json.loads(clean_c)
        except Exception:
            copy_matrix = {
                "email_hook": "Eliminate multi-agent compute contention with cooperative Nash allocation.",
                "social_snippet": "Why are your AI agents fighting over API limits?",
                "search_ad_copy": "Autonomous Swarm OS | Cooperative CPU Resource Management"
            }

        worker_outputs.append({
            "worker_name": "Copy Matrix Generator",
            "output_text": json.dumps(copy_matrix),
            "tokens": tokens_2,
        })

        if pacing_delay_s > 0:
            await asyncio.sleep(pacing_delay_s)

        # -------------------------------------------------------------
        # WORKER 3: Channel Allocator (new)
        # -------------------------------------------------------------
        chan_prompt = (
            f"As Channel Allocator, given the cohorts: {json.dumps(segments)} and copy: {json.dumps(copy_matrix)}, "
            f"assign each cohort to email, social, or paid search with a one-line reason.\n"
            f"Output strict JSON array with objects containing 'segment', 'channel', 'reason'."
        )
        chan_res = await llm_client.generate(
            prompt=chan_prompt,
            system_prompt="You are a marketing media mix allocator. Output strict JSON array."
        )
        tokens_3 = chan_res.get("tokens_used", 290)
        total_tokens_used += tokens_3
        step_modes.append(chan_res.get("mode", "mock"))

        channel_plan = []
        try:
            clean_ch = chan_res.get("text", "").strip()
            if clean_ch.startswith("```"):
                clean_ch = clean_ch.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            channel_plan = json.loads(clean_ch)
            if not isinstance(channel_plan, list):
                channel_plan = [channel_plan]
        except Exception:
            channel_plan = [
                {"segment": "Growth CTOs", "channel": "email", "reason": "Direct executive outreach generates highest conversion."}
            ]

        worker_outputs.append({
            "worker_name": "Channel Allocator",
            "output_text": json.dumps(channel_plan),
            "tokens": tokens_3,
        })

        # -------------------------------------------------------------
        # Reputation Update & Result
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
                "segments": segments,
                "copy_matrix": copy_matrix,
                "channel_allocation": channel_plan,
            },
            "worker_outputs": worker_outputs,
        }

        self.last_run_mode = overall_mode
        self.last_run_telemetry = result
        return result


marketing_queen = MarketingQueen()
