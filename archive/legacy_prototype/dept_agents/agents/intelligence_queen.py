"""
SynapseOS Intelligence Queen — Autonomous Competitive Intelligence Orchestrator.

Workers:
1. Signal Harvester: Scans and summarizes external market/competitor signals.
2. Competitor Watcher: Diffs previous and current competitor states.
3. Synthesis Node: Combines signals and state diffs into an executive brief.
"""

import time
import json
import asyncio
import logging
from typing import Dict, Any, List, Optional
from app.llm_client import llm_client
from app.reputation import get_reputation, update_reputation

logger = logging.getLogger("synapseos.dept_agents.intelligence")


class IntelligenceQueen:
    def __init__(self):
        self.department_name = "Intelligence"
        self.last_run_mode: str = "mock"
        self.last_run_telemetry: Optional[Dict[str, Any]] = None

    def get_pre_bid(
        self,
        domain: str = "Multi-agent orchestration systems",
        num_competitors: int = 3,
        deadline_s: float = 2.0,
    ) -> Dict[str, Any]:
        """Phase 1: Returns bidding telemetry without LLM calls."""
        claimed_V = 5.0
        allocator_W = 22.0
        allocator_D = max(1.2, min(2.8, float(deadline_s)))
        tokens_est = 2000.0
        rep_before = get_reputation(self.department_name)

        return {
            "name": self.department_name,
            "department": self.department_name,
            "V": claimed_V,
            "W": allocator_W,
            "D": allocator_D,
            "reputation_before": rep_before,
            "metadata": {
                "domain": domain,
                "num_competitors": num_competitors,
                "claimed_token_budget": tokens_est,
            }
        }

    async def execute(self, pre_bid: Dict[str, Any], f_i_granted: float) -> Dict[str, Any]:
        """Phase 2: Executes Signal Harvester, Competitor Watcher, Synthesis Node."""
        start_wall_clock = time.time()
        meta = pre_bid.get("metadata", {})
        domain = meta.get("domain", "Multi-agent systems")
        claimed_tokens = meta.get("claimed_token_budget", 2000.0)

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
        # WORKER 1: Signal Harvester
        # -------------------------------------------------------------
        harv_prompt = (
            f"As Signal Harvester, synthesize 3 competitor signals in '{domain}'. "
            f"Output strict JSON array with keys: 'competitor', 'signal', 'impact'."
        )
        harv_res = await llm_client.generate(
            prompt=harv_prompt,
            system_prompt="You are a competitive intelligence signal harvester. Output strict JSON array."
        )
        tokens_1 = harv_res.get("tokens_used", 360)
        total_tokens_used += tokens_1
        step_modes.append(harv_res.get("mode", "mock"))

        signals = []
        try:
            clean = harv_res.get("text", "").strip()
            if clean.startswith("```"):
                clean = clean.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            signals = json.loads(clean)
            if not isinstance(signals, list):
                signals = [signals]
        except Exception:
            signals = [
                {"competitor": "AgentScale", "signal": "Workflow editor launch", "impact": "medium"},
                {"competitor": "SwarmCore", "signal": "Latency reduction benchmark", "impact": "high"},
            ]

        worker_outputs.append({
            "worker_name": "Signal Harvester",
            "output_text": json.dumps(signals),
            "tokens": tokens_1,
        })

        if pacing_delay_s > 0:
            await asyncio.sleep(pacing_delay_s)

        # -------------------------------------------------------------
        # WORKER 2: Competitor Watcher
        # -------------------------------------------------------------
        fake_prior_state = {"pricing": "per-token", "security_tier": "SOC2 In-Progress"}
        fake_curr_state = {"pricing": "seat-based license", "security_tier": "SOC2 Type II Certified"}
        watch_prompt = (
            f"As Competitor Watcher, diff two competitor states:\n"
            f"Prior: {json.dumps(fake_prior_state)}\n"
            f"Current: {json.dumps(fake_curr_state)}\n"
            f"Output strict JSON with keys: 'changes_detected', 'diff_summary', 'threat_level'."
        )
        watch_res = await llm_client.generate(
            prompt=watch_prompt,
            system_prompt="You are a competitive watcher diff engine. Output strict JSON."
        )
        tokens_2 = watch_res.get("tokens_used", 290)
        total_tokens_used += tokens_2
        step_modes.append(watch_res.get("mode", "mock"))

        watcher_diff = {}
        try:
            clean_w = watch_res.get("text", "").strip()
            if clean_w.startswith("```"):
                clean_w = clean_w.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            watcher_diff = json.loads(clean_w)
        except Exception:
            watcher_diff = {
                "changes_detected": True,
                "diff_summary": ["Shifted pricing model", "Completed SOC2 Type II certification"],
                "threat_level": "moderate"
            }

        worker_outputs.append({
            "worker_name": "Competitor Watcher",
            "output_text": json.dumps(watcher_diff),
            "tokens": tokens_2,
        })

        if pacing_delay_s > 0:
            await asyncio.sleep(pacing_delay_s)

        # -------------------------------------------------------------
        # WORKER 3: Synthesis Node
        # -------------------------------------------------------------
        synth_prompt = (
            f"As Synthesis Node, combine signals: {json.dumps(signals)} and diffs: {json.dumps(watcher_diff)} "
            f"into one strategic brief. Output strict JSON with keys: 'executive_brief', 'strategic_recommendations'."
        )
        synth_res = await llm_client.generate(
            prompt=synth_prompt,
            system_prompt="You are an executive market synthesis analyst. Output strict JSON."
        )
        tokens_3 = synth_res.get("tokens_used", 380)
        total_tokens_used += tokens_3
        step_modes.append(synth_res.get("mode", "mock"))

        synthesis_brief = {}
        try:
            clean_s = synth_res.get("text", "").strip()
            if clean_s.startswith("```"):
                clean_s = clean_s.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            synthesis_brief = json.loads(clean_s)
        except Exception:
            synthesis_brief = {
                "executive_brief": "Competitor landscape shows rapid convergence toward governance.",
                "strategic_recommendations": ["Highlight cooperative Nash cycle allocation guarantees."]
            }

        worker_outputs.append({
            "worker_name": "Synthesis Node",
            "output_text": json.dumps(synthesis_brief),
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
                "signals": signals,
                "diff": watcher_diff,
                "synthesis": synthesis_brief,
            },
            "worker_outputs": worker_outputs,
        }

        self.last_run_mode = overall_mode
        self.last_run_telemetry = result
        return result


intelligence_queen = IntelligenceQueen()
