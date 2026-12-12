"""
Test Suite: Mock-mode verification for all new worker agents across the 7 departments.
Asserts that each worker produces well-formed, valid domain data in mock mode.
"""

import os
import json
import pytest
import asyncio

os.environ["FAST_MOCK"] = "1"

from app.llm_client import llm_client
from dept_agents.agents.sales_queen import sales_queen
from dept_agents.agents.marketing_queen import marketing_queen
from dept_agents.agents.operations_queen import operations_queen
from dept_agents.agents.intelligence_queen import intelligence_queen
from dept_agents.agents.customer_queen import customer_queen
from dept_agents.agents.backoffice_queen import backoffice_queen
from dept_agents.agents.deals_queen import deals_queen


# -------------------------------------------------------------
# 1. SALES WORKER: Pipeline Scorer (new worker)
# -------------------------------------------------------------
def test_worker_sales_pipeline_scorer():
    prompt = "As Pipeline Scorer, score each drafted lead 1-10 on close probability given lead and email copy."
    res = asyncio.run(llm_client.generate(prompt))
    assert res["mode"] == "mock"
    data = json.loads(res["text"])
    assert "score" in data and isinstance(data["score"], int)
    assert 1 <= data["score"] <= 10
    assert "reasoning" in data


# -------------------------------------------------------------
# 2. MARKETING WORKER: Channel Allocator (new worker)
# -------------------------------------------------------------
def test_worker_marketing_channel_allocator():
    prompt = "As Channel Allocator, picks a channel per segment: email, social, or paid search with a one-line reason."
    res = asyncio.run(llm_client.generate(prompt))
    assert res["mode"] == "mock"
    data = json.loads(res["text"])
    assert isinstance(data, list) and len(data) >= 1
    for item in data:
        assert "segment" in item
        assert "channel" in item and item["channel"] in ["email", "social", "paid search"]
        assert "reason" in item


# -------------------------------------------------------------
# 3. OPERATIONS WORKERS (3 new workers)
# -------------------------------------------------------------
def test_worker_operations_compute_balancer():
    prompt = "As Compute Balancer, given current cluster task loads, decide a rebalance plan."
    res = asyncio.run(llm_client.generate(prompt))
    assert res["mode"] == "mock"
    data = json.loads(res["text"])
    assert "action" in data and "shift" in data and "status" in data


def test_worker_operations_cache_coordinator():
    prompt = "As Cache Coordinator, given current cache state, decide what to evict."
    res = asyncio.run(llm_client.generate(prompt))
    assert res["mode"] == "mock"
    data = json.loads(res["text"])
    assert "eviction_target" in data and "freed_mb" in data and data["freed_mb"] > 0


def test_worker_operations_latency_sentinel():
    prompt = "As Latency Sentinel, evaluate endpoint response times against SLA and flag breaches."
    res = asyncio.run(llm_client.generate(prompt))
    assert res["mode"] == "mock"
    data = json.loads(res["text"])
    assert "breaches" in data and isinstance(data["breaches"], list)
    assert "system_status" in data


# -------------------------------------------------------------
# 4. INTELLIGENCE WORKERS (3 new workers)
# -------------------------------------------------------------
def test_worker_intelligence_signal_harvester():
    prompt = "As Signal Harvester, synthesize 3 competitor signals in multi-agent orchestration."
    res = asyncio.run(llm_client.generate(prompt))
    assert res["mode"] == "mock"
    data = json.loads(res["text"])
    assert isinstance(data, list) and len(data) == 3
    for s in data:
        assert "competitor" in s and "signal" in s and "impact" in s


def test_worker_intelligence_competitor_watcher():
    prompt = "As Competitor Watcher, diff two competitor states and flag changes."
    res = asyncio.run(llm_client.generate(prompt))
    assert res["mode"] == "mock"
    data = json.loads(res["text"])
    assert "changes_detected" in data and "diff_summary" in data


def test_worker_intelligence_synthesis_node():
    prompt = "As Synthesis Node, combine signals and diffs into an executive brief."
    res = asyncio.run(llm_client.generate(prompt))
    assert res["mode"] == "mock"
    data = json.loads(res["text"])
    assert "executive_brief" in data and "strategic_recommendations" in data


# -------------------------------------------------------------
# 5. CUSTOMER WORKERS (3 new workers)
# -------------------------------------------------------------
def test_worker_customer_sentiment_radar():
    prompt = "As Sentiment Radar, evaluate support ticket sentiment and score."
    res = asyncio.run(llm_client.generate(prompt))
    assert res["mode"] == "mock"
    data = json.loads(res["text"])
    assert "sentiment" in data and "score" in data and "key_complaint" in data


def test_worker_customer_retention_agent():
    prompt = "As Retention Agent, draft a retention offer if sentiment is negative."
    res = asyncio.run(llm_client.generate(prompt))
    assert res["mode"] == "mock"
    data = json.loads(res["text"])
    assert "retention_offer" in data and "status" in data


def test_worker_customer_resolution_synthesizer():
    prompt = "As Resolution Synthesizer, summarize ticket resolution."
    res = asyncio.run(llm_client.generate(prompt))
    assert res["mode"] == "mock"
    data = json.loads(res["text"])
    assert "resolution_summary" in data and "status" in data


# -------------------------------------------------------------
# 6. BACK OFFICE WORKERS (3 new workers)
# -------------------------------------------------------------
def test_worker_backoffice_invoice_reconciler():
    prompt = "As Invoice Reconciler, reconcile invoice against ledger line."
    res = asyncio.run(llm_client.generate(prompt))
    assert res["mode"] == "mock"
    data = json.loads(res["text"])
    assert "match" in data and "discrepancy" in data and "invoice_id" in data


def test_worker_backoffice_ledger_validator():
    prompt = "As Ledger Validator, check arithmetic balance for ledger entry."
    res = asyncio.run(llm_client.generate(prompt))
    assert res["mode"] == "mock"
    data = json.loads(res["text"])
    assert "valid" in data and "arithmetic_checksum" in data


def test_worker_backoffice_compliance_auditor():
    prompt = "As Compliance Auditor, verify transaction policy threshold."
    res = asyncio.run(llm_client.generate(prompt))
    assert res["mode"] == "mock"
    data = json.loads(res["text"])
    assert "compliant" in data and "threshold_exceeded" in data and "action" in data


# -------------------------------------------------------------
# 7. DEALS WORKERS (3 new workers)
# -------------------------------------------------------------
def test_worker_deals_term_sheet_analyzer():
    prompt = "As Term Sheet Analyzer, extract key terms from deal text."
    res = asyncio.run(llm_client.generate(prompt))
    assert res["mode"] == "mock"
    data = json.loads(res["text"])
    assert "deal_size_annual" in data and "commitment_months" in data and "sla_tier" in data


def test_worker_deals_valuation_modeler():
    prompt = "As Valuation Modeler, calculate valuation bounds and valuation range."
    res = asyncio.run(llm_client.generate(prompt))
    assert res["mode"] == "mock"
    data = json.loads(res["text"])
    assert "arr_multiple" in data and "implied_valuation_low" in data and "implied_valuation_high" in data


def test_worker_deals_concession_arbiter():
    prompt = "As Concession Arbiter, resolve negotiating positions and propose middle ground."
    res = asyncio.run(llm_client.generate(prompt))
    assert res["mode"] == "mock"
    data = json.loads(res["text"])
    assert "proposed_middle_ground" in data and "seller_concession" in data and "buyer_concession" in data
