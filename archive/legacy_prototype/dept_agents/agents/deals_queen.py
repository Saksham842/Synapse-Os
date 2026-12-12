"""
SynapseOS Deals Queen — Autonomous Deal Desk & Contract Negotiation Orchestrator.

Workers:
1. Term Sheet Analyzer: Parses contract terms, SLA tiers, and covenants.
2. Valuation Modeler: Derives ARR multiples and implied customer valuation bounds.
3. Concession Arbiter: Synthesizes mutually viable middle-ground deal concessions.
"""

import time
import json
import asyncio
import logging
from typing import Dict, Any, List, Optional
from app.llm_client import llm_client
from app.reputation import get_reputation, update_reputation

logger = logging.getLogger("synapseos.dept_agents.deals")


class DealsQueen:
    def __init__(self):
        self.department_name = "Deals"
        self.last_run_mode: str = "mock"
        self.last_run_telemetry: Optional[Dict[str, Any]] = None

    def get_pre_bid(
        self,
        deal_id: str = "DEAL-ENT-2026-X",
        target_acv: float = 320000.00,
        deadline_s: float = 0.8,
    ) -> Dict[str, Any]:
        """Phase 1: Returns bidding telemetry without LLM calls."""
        claimed_V = 11.5
        allocator_W = 34.0
        allocator_D = max(0.7, min(1.5, float(deadline_s)))
        tokens_est = 2400.0
        rep_before = get_reputation(self.department_name)

        return {
            "name": self.department_name,
            "department": self.department_name,
            "V": claimed_V,
            "W": allocator_W,
            "D": allocator_D,
            "reputation_before": rep_before,
            "metadata": {
                "deal_id": deal_id,
                "target_acv": target_acv,
                "claimed_token_budget": tokens_est,
            }
        }

    async def execute(self, pre_bid: Dict[str, Any], f_i_granted: float) -> Dict[str, Any]:
        """Phase 2: Executes Term Sheet Analyzer, Valuation Modeler, Concession Arbiter."""
        start_wall_clock = time.time()
        claimed_tokens = pre_bid.get("metadata", {}).get("claimed_token_budget", 2400.0)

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

        fake_deal_text = (
            "Enterprise Master Services Agreement: 24-month commitment at $320,000 annual recurring fee. "
            "Includes dedicated Nash allocation partition with 99.99% uptime guarantee. Non-exclusive."
        )

        # -------------------------------------------------------------
        # WORKER 1: Term Sheet Analyzer
        # -------------------------------------------------------------
        term_prompt = (
            f"As Term Sheet Analyzer, extract key terms from deal text: '{fake_deal_text}'. "
            f"Output strict JSON with keys: 'deal_size_annual', 'commitment_months', 'sla_tier', 'exclusivity_clause', 'key_clauses'."
        )
        term_res = await llm_client.generate(
            prompt=term_prompt,
            system_prompt="You are a legal deal desk term sheet analyzer. Output strict JSON."
        )
        tokens_1 = term_res.get("tokens_used", 310)
        total_tokens_used += tokens_1
        step_modes.append(term_res.get("mode", "mock"))

        term_data = {}
        try:
            clean = term_res.get("text", "").strip()
            if clean.startswith("```"):
                clean = clean.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            term_data = json.loads(clean)
        except Exception:
            term_data = {
                "deal_size_annual": 320000.00,
                "commitment_months": 24,
                "sla_tier": "99.99%",
                "exclusivity_clause": False,
                "key_clauses": ["Dedicated Nash partition", "Net-30 billing cycle"]
            }

        worker_outputs.append({
            "worker_name": "Term Sheet Analyzer",
            "output_text": json.dumps(term_data),
            "tokens": tokens_1,
        })

        if pacing_delay_s > 0:
            await asyncio.sleep(pacing_delay_s)

        # -------------------------------------------------------------
        # WORKER 2: Valuation Modeler
        # -------------------------------------------------------------
        fake_metrics = {"current_arr": 320000.00, "growth_rate_pct": 115, "net_retention_pct": 124}
        val_prompt = (
            f"As Valuation Modeler, calculate valuation bounds for metrics: {json.dumps(fake_metrics)}. "
            f"Output strict JSON with keys: 'arr_multiple', 'implied_valuation_low', 'implied_valuation_high', 'confidence_score'."
        )
        val_res = await llm_client.generate(
            prompt=val_prompt,
            system_prompt="You are a strategic SaaS valuation modeler. Output strict JSON."
        )
        tokens_2 = val_res.get("tokens_used", 280)
        total_tokens_used += tokens_2
        step_modes.append(val_res.get("mode", "mock"))

        valuation_data = {}
        try:
            clean_v = val_res.get("text", "").strip()
            if clean_v.startswith("```"):
                clean_v = clean_v.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            valuation_data = json.loads(clean_v)
        except Exception:
            valuation_data = {
                "arr_multiple": 9.2,
                "implied_valuation_low": 2800000.00,
                "implied_valuation_high": 3400000.00,
                "confidence_score": 0.88
            }

        worker_outputs.append({
            "worker_name": "Valuation Modeler",
            "output_text": json.dumps(valuation_data),
            "tokens": tokens_2,
        })

        if pacing_delay_s > 0:
            await asyncio.sleep(pacing_delay_s)

        # -------------------------------------------------------------
        # WORKER 3: Concession Arbiter
        # -------------------------------------------------------------
        fake_seller_pos = {"price": 320000, "term": "1-year commitment", "discount": "0%"}
        fake_buyer_pos = {"price": 270000, "term": "1-year commitment", "discount": "15.6%"}
        arb_prompt = (
            f"As Concession Arbiter, resolve negotiating positions between Seller: {json.dumps(fake_seller_pos)} "
            f"and Buyer: {json.dumps(fake_buyer_pos)}. Output strict JSON with keys: 'proposed_middle_ground', 'seller_concession', 'buyer_concession', 'probability_of_mutual_agreement'."
        )
        arb_res = await llm_client.generate(
            prompt=arb_prompt,
            system_prompt="You are a commercial deal concession arbiter. Output strict JSON."
        )
        tokens_3 = arb_res.get("tokens_used", 320)
        total_tokens_used += tokens_3
        step_modes.append(arb_res.get("mode", "mock"))

        concession_data = {}
        try:
            clean_c = arb_res.get("text", "").strip()
            if clean_c.startswith("```"):
                clean_c = clean_c.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            concession_data = json.loads(clean_c)
        except Exception:
            concession_data = {
                "proposed_middle_ground": "Grant 12% pricing discount in exchange for 2-year contract commitment and co-marketing rights.",
                "seller_concession": "12% discount",
                "buyer_concession": "2-year commitment",
                "probability_of_mutual_agreement": 0.84
            }

        worker_outputs.append({
            "worker_name": "Concession Arbiter",
            "output_text": json.dumps(concession_data),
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
                "term_sheet_analyzer": term_data,
                "valuation_modeler": valuation_data,
                "concession_arbiter": concession_data,
            },
            "worker_outputs": worker_outputs,
        }

        self.last_run_mode = overall_mode
        self.last_run_telemetry = result
        return result


deals_queen = DealsQueen()
