"""
SynapseOS Sales Queen — Autonomous Sales Department Orchestrator.

Workers:
1. Lead Scraper Worker: Generates candidate enterprise target profiles.
2. Outbound Drafter Worker: Crafts tailored 3-sentence outreach copy.
3. Pipeline Scorer Worker: Scores each drafted lead 1-10 on close probability.
"""

import time
import json
import asyncio
import logging
from typing import Dict, Any, List, Optional
from app.llm_client import llm_client
from app.reputation import get_reputation, update_reputation

logger = logging.getLogger("synapseos.dept_agents.sales")


class SalesQueen:
    def __init__(self):
        self.department_name = "Sales"
        self.last_run_mode: str = "mock"
        self.last_run_telemetry: Optional[Dict[str, Any]] = None

    def get_pre_bid(
        self,
        goal: str = "Enterprise SaaS outbound pipeline generation",
        target_desc: str = "B2B SaaS companies with 50-200 employees",
        num_leads: int = 2,
        deadline_s: float = 1.0,
    ) -> Dict[str, Any]:
        """
        Phase 1: Returns bidding telemetry (V, W, D, rep_before) without running any LLMs.
        """
        num_leads = max(1, min(10, int(num_leads)))
        goal_lower = goal.lower()

        if any(w in goal_lower for w in ["urgent", "critical", "tier-1", "q4"]):
            claimed_V = 13.0
        elif any(w in goal_lower for w in ["low", "exploratory"]):
            claimed_V = 6.0
        else:
            claimed_V = 10.5

        # ~1000 tokens per lead expected across scraper + drafter + scorer
        tokens_est = float(num_leads * 1000)
        allocator_W = float(num_leads * 18.0)
        allocator_D = max(0.8, min(2.0, float(deadline_s)))
        rep_before = get_reputation(self.department_name)

        return {
            "name": self.department_name,
            "department": self.department_name,
            "V": claimed_V,
            "W": allocator_W,
            "D": allocator_D,
            "reputation_before": rep_before,
            "metadata": {
                "goal": goal,
                "target_desc": target_desc,
                "num_leads": num_leads,
                "claimed_token_budget": tokens_est,
            }
        }

    async def execute(self, pre_bid: Dict[str, Any], f_i_granted: float) -> Dict[str, Any]:
        """
        Phase 2: Executes 3 workers in sequence under Nash-allocated f_i pacing.
        """
        start_wall_clock = time.time()
        meta = pre_bid.get("metadata", {})
        goal = meta.get("goal", "Enterprise SaaS outbound pipeline generation")
        target_desc = meta.get("target_desc", "B2B SaaS companies with 50-200 employees")
        num_leads = meta.get("num_leads", 2)
        claimed_tokens = meta.get("claimed_token_budget", float(num_leads * 1000))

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
        # WORKER 1: Lead Scraper
        # -------------------------------------------------------------
        lead_prompt = (
            f"Generate exactly {num_leads} realistic B2B target company lead profiles for:\n"
            f"Target Description: {target_desc}\n"
            f"Goal: {goal}\n"
            f"Output strict JSON array with keys: 'name', 'title', 'company', 'fit_reason'."
        )
        lead_res = await llm_client.generate(
            prompt=lead_prompt,
            system_prompt="You are an enterprise sales lead scraper. Output strict JSON array."
        )
        tokens_1 = lead_res.get("tokens_used", 350)
        total_tokens_used += tokens_1
        step_modes.append(lead_res.get("mode", "mock"))

        leads = []
        try:
            clean = lead_res.get("text", "").strip()
            if clean.startswith("```"):
                clean = clean.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            leads = json.loads(clean)
            if not isinstance(leads, list):
                leads = [leads]
        except Exception:
            leads = []

        leads = leads[:num_leads]
        while len(leads) < num_leads:
            i = len(leads)
            leads.append({
                "name": f"Enterprise Prospect {i+1}",
                "title": "VP of Revenue Operations",
                "company": f"Nexus Tech {i+1}",
                "fit_reason": f"Matches criteria: {target_desc}",
            })

        worker_outputs.append({
            "worker_name": "Lead Scraper",
            "output_text": json.dumps(leads),
            "tokens": tokens_1,
        })

        if pacing_delay_s > 0:
            await asyncio.sleep(pacing_delay_s)

        # -------------------------------------------------------------
        # WORKER 2: Outbound Drafter
        # -------------------------------------------------------------
        emails = []
        total_draft_tokens = 0
        for lead in leads:
            draft_prompt = (
                f"Write a concise 3-sentence B2B outbound email from Alex at SynapseOS to:\n"
                f"Prospect: {lead.get('name')} ({lead.get('title')} at {lead.get('company')})\n"
                f"Context: {lead.get('fit_reason')}\n"
                f"Value proposition: Cooperative Nash Bargaining CPU cycle allocation for AI agents."
            )
            email_res = await llm_client.generate(
                prompt=draft_prompt,
                system_prompt="You are an expert executive copywriter."
            )
            t_email = email_res.get("tokens_used", 250)
            total_draft_tokens += t_email
            step_modes.append(email_res.get("mode", "mock"))
            emails.append({
                "recipient": f"{lead.get('name')} <{lead.get('company')}>",
                "subject": f"Autonomous agent orchestration for {lead.get('company')}",
                "body": email_res.get("text", ""),
                "tokens": t_email,
            })

        total_tokens_used += total_draft_tokens
        worker_outputs.append({
            "worker_name": "Outbound Drafter",
            "output_text": json.dumps(emails),
            "tokens": total_draft_tokens,
        })

        if pacing_delay_s > 0:
            await asyncio.sleep(pacing_delay_s)

        # -------------------------------------------------------------
        # WORKER 3: Pipeline Scorer (new)
        # -------------------------------------------------------------
        scorer_prompt = (
            f"As Pipeline Scorer, score each drafted lead 1-10 on close probability given the lead and email copy:\n"
            f"Leads: {json.dumps(leads)}\n"
            f"Emails: {json.dumps(emails)}\n"
            f"Return JSON object with 'score' (int 1-10) and 'reasoning' (one sentence)."
        )
        score_res = await llm_client.generate(
            prompt=scorer_prompt,
            system_prompt="You are an enterprise pipeline scoring agent. Score close probability 1-10."
        )
        tokens_3 = score_res.get("tokens_used", 220)
        total_tokens_used += tokens_3
        step_modes.append(score_res.get("mode", "mock"))

        pipeline_score_data = {}
        try:
            clean_s = score_res.get("text", "").strip()
            if clean_s.startswith("```"):
                clean_s = clean_s.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            pipeline_score_data = json.loads(clean_s)
        except Exception:
            pipeline_score_data = {
                "score": 8,
                "reasoning": "High ICP alignment with strong executive value proposition."
            }

        worker_outputs.append({
            "worker_name": "Pipeline Scorer",
            "output_text": json.dumps(pipeline_score_data),
            "tokens": tokens_3,
        })

        # -------------------------------------------------------------
        # Reputation Update & Telemetry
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
                "leads": leads,
                "emails": emails,
                "pipeline_score": pipeline_score_data,
            },
            "worker_outputs": worker_outputs,
        }

        self.last_run_mode = overall_mode
        self.last_run_telemetry = result
        return result


sales_queen = SalesQueen()
