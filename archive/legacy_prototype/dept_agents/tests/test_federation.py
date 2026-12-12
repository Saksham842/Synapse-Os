"""
Test Suite: Direct Queen-to-Queen Federation & Trust Verification Protocol.

Verifies:
1. Marketing signs request, Sales verifies HMAC and timestamp.
2. Sales returns signed response, Marketing verifies HMAC and freshness.
3. Marketing executes semantic trust/anomaly check and passes well-formed payload.
4. Tampered payload is detected and rejected.
5. Replay attack (stale timestamp) is rejected.
6. Prints formatted before/after demonstration log lines for Dr. Kishor.
"""

import time
import pytest
import asyncio

from dept_agents.federation import (
    sign_request,
    verify_request,
    check_payload_trust,
    query_sales_for_open_deals,
)


def test_federation_direct_communication_and_trust():
    # -------------------------------------------------------------
    # 1. Successful Federation Call between Marketing and Sales
    # -------------------------------------------------------------
    result = asyncio.run(query_sales_for_open_deals(
        query_text="any open deals with overlapping target accounts?"
    ))

    print("\n" + "=" * 80)
    print(" " * 15 + "FEDERATION DEMO FOR DR. KISHOR (SHOW-AND-TELL)")
    print("=" * 80)
    print(f"[DEMO LOG] Status: {result['status']}")
    print(f"[DEMO LOG] Signature Valid: {result['signature_valid']}")
    print(f"[DEMO LOG] Semantic Trust Status: {result['anomaly_status']}")
    print(f"[DEMO LOG] Verified Data: {result['data']}")
    print("=" * 80 + "\n")

    assert result["status"] == "success"
    assert result["trusted"] is True
    assert result["signature_valid"] is True
    assert "open_accounts" in result["data"]


def test_federation_tampered_payload_rejected():
    """Verify that any tampering of the payload invalidates the signature."""
    original_payload = {"account": "Enterprise Corp", "deal_size": 250000}
    signed = sign_request(sender_name="Sales", payload=original_payload)

    # Signature valid initially
    assert verify_request(signed) is True

    # Malicious actor tampers with deal size
    tampered = dict(signed)
    tampered["payload"] = {"account": "Enterprise Corp", "deal_size": 9999999}

    assert verify_request(tampered) is False, "Tampered payload must fail signature verification"


def test_federation_replay_attack_rejected():
    """Verify that an expired timestamp (>30s old) is rejected."""
    payload = {"account": "Old Deal"}
    stale_signed = sign_request(sender_name="Sales", payload=payload)
    stale_signed["timestamp"] = time.time() - 45.0  # 45 seconds old

    assert verify_request(stale_signed, max_age_s=30.0) is False, "Stale payload must fail replay check"


def test_federation_semantic_anomaly_detection():
    """Verify anomaly heuristic flags mismatched or empty payloads."""
    # Empty / too small payload
    too_short_payload = {"a": 1}
    trusted, reason = check_payload_trust(too_short_payload, expected_topic="open_deals")
    assert trusted is False
    assert "anomalous" in reason

    # Mismatched topic payload (no deal keywords)
    irrelevant_payload = {
        "status": "ok",
        "random_field": "weather is sunny today in mountain view california"
    }
    trusted_irr, reason_irr = check_payload_trust(irrelevant_payload, expected_topic="open_deals")
    assert trusted_irr is False
    assert reason_irr == "anomalous_topic_mismatch"
