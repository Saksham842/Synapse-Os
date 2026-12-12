"""
SynapseOS Back Office Queen — Autonomous Finance & Compliance Orchestrator.

Workers:
1. Invoice Reconciler: Matches accounts payable invoices to general ledger entries.
2. Ledger Validator: Validates debit/credit balance arithmetic and checksums.
3. Compliance Auditor: Audits expenditure against statutory and internal thresholds.
"""

import time
import json
import asyncio
import logging
from typing import Dict, Any, List, Optional
from app.llm_client import llm_client
from app.reputation import get_reputation, update_reputation

logger = logging.getLogger("synapseos.dept_agents.backoffice")


class BackOfficeQueen:
    def __init__(self):
        self.department_name = "Back Office"
        self.last_run_mode: str = "mock"
        self.last_run_telemetry: Optional[Dict[str, Any]] = None

    def get_pre_bid(
        self,
        batch_id: str = "FIN-BATCH-402",
        items_count: int = 10,
        deadline_s: float = 1.8,
    ) -> Dict[str, Any]:
        """Phase 1: Returns bidding telemetry without LLM calls."""
        claimed_V = 5.5
        allocator_W = 20.0
        allocator_D = max(1.1, min(2.5, float(deadline_s)))
        tokens_est = 1900.0
        rep_before = get_reputation(self.department_name)

        return {
            "name": self.department_name,
            "department": self.department_name,
            "V": claimed_V,
            "W": allocator_W,
            "D": allocator_D,
            "reputation_before": rep_before,
            "metadata": {
                "batch_id": batch_id,
                "items_count": items_count,
                "claimed_token_budget": tokens_est,
            }
        }

    async def execute(self, pre_bid: Dict[str, Any], f_i_granted: float) -> Dict[str, Any]:
        """Phase 2: Executes Invoice Reconciler, Ledger Validator, Compliance Auditor."""
        start_wall_clock = time.time()
        claimed_tokens = pre_bid.get("metadata", {}).get("claimed_token_budget", 1900.0)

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
        # WORKER 1: Invoice Reconciler
        # -------------------------------------------------------------
        fake_invoice = {"invoice_id": "INV-2026-089", "amount": 14500.00, "vendor": "CloudGPU Compute Corp"}
        fake_ledger_line = {"entry_id": "GL-9941", "amount": 14050.00, "vendor": "CloudGPU Compute Corp"}
        rec_prompt = (
            f"As Invoice Reconciler, reconcile invoice: {json.dumps(fake_invoice)} against ledger line: {json.dumps(fake_ledger_line)}. "
            f"Output strict JSON with keys: 'match', 'invoice_id', 'invoice_amount', 'ledger_amount', 'discrepancy', 'flag'."
        )
        rec_res = await llm_client.generate(
            prompt=rec_prompt,
            system_prompt="You are an enterprise invoice reconciliation worker. Output strict JSON."
        )
        tokens_1 = rec_res.get("tokens_used", 270)
        total_tokens_used += tokens_1
        step_modes.append(rec_res.get("mode", "mock"))

        reconcile_data = {}
        try:
            clean = rec_res.get("text", "").strip()
            if clean.startswith("```"):
                clean = clean.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            reconcile_data = json.loads(clean)
        except Exception:
            reconcile_data = {
                "match": False,
                "invoice_id": "INV-2026-089",
                "invoice_amount": 14500.00,
                "ledger_amount": 14050.00,
                "discrepancy": 450.00,
                "flag": "unreconciled_sales_tax_variance"
            }

        worker_outputs.append({
            "worker_name": "Invoice Reconciler",
            "output_text": json.dumps(reconcile_data),
            "tokens": tokens_1,
        })

        if pacing_delay_s > 0:
            await asyncio.sleep(pacing_delay_s)

        # -------------------------------------------------------------
        # WORKER 2: Ledger Validator
        # -------------------------------------------------------------
        fake_ledger_entry = {"debits": 84200.00, "credits": 84200.00, "account_count": 14}
        val_prompt = (
            f"As Ledger Validator, check arithmetic balance for: {json.dumps(fake_ledger_entry)}. "
            f"Output strict JSON with keys: 'valid', 'debits_total', 'credits_total', 'arithmetic_checksum', 'status'."
        )
        val_res = await llm_client.generate(
            prompt=val_prompt,
            system_prompt="You are a general ledger validation auditor. Output strict JSON."
        )
        tokens_2 = val_res.get("tokens_used", 250)
        total_tokens_used += tokens_2
        step_modes.append(val_res.get("mode", "mock"))

        validator_data = {}
        try:
            clean_v = val_res.get("text", "").strip()
            if clean_v.startswith("```"):
                clean_v = clean_v.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            validator_data = json.loads(clean_v)
        except Exception:
            validator_data = {
                "valid": True,
                "debits_total": 84200.00,
                "credits_total": 84200.00,
                "arithmetic_checksum": "verified",
                "status": "ledger_balanced"
            }

        worker_outputs.append({
            "worker_name": "Ledger Validator",
            "output_text": json.dumps(validator_data),
            "tokens": tokens_2,
        })

        if pacing_delay_s > 0:
            await asyncio.sleep(pacing_delay_s)

        # -------------------------------------------------------------
        # WORKER 3: Compliance Auditor
        # -------------------------------------------------------------
        fake_transaction = {"tx_id": "TX-901", "amount": 65000.00, "policy_threshold": 50000.00, "category": "GPU_CAPEX"}
        aud_prompt = (
            f"As Compliance Auditor, verify transaction policy threshold: {json.dumps(fake_transaction)}. "
            f"Output strict JSON with keys: 'compliant', 'threshold_exceeded', 'transaction_amount', 'threshold_limit', 'action'."
        )
        aud_res = await llm_client.generate(
            prompt=aud_prompt,
            system_prompt="You are a financial compliance auditor. Output strict JSON."
        )
        tokens_3 = aud_res.get("tokens_used", 280)
        total_tokens_used += tokens_3
        step_modes.append(aud_res.get("mode", "mock"))

        compliance_data = {}
        try:
            clean_a = aud_res.get("text", "").strip()
            if clean_a.startswith("```"):
                clean_a = clean_a.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            compliance_data = json.loads(clean_a)
        except Exception:
            compliance_data = {
                "compliant": False,
                "threshold_exceeded": True,
                "transaction_amount": 65000.00,
                "threshold_limit": 50000.00,
                "action": "escalate_to_head_of_finance"
            }

        worker_outputs.append({
            "worker_name": "Compliance Auditor",
            "output_text": json.dumps(compliance_data),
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
                "invoice_reconciler": reconcile_data,
                "ledger_validator": validator_data,
                "compliance_auditor": compliance_data,
            },
            "worker_outputs": worker_outputs,
        }

        self.last_run_mode = overall_mode
        self.last_run_telemetry = result
        return result


backoffice_queen = BackOfficeQueen()
