"""
SynapseOS Queen-to-Queen Direct Federation & Trust Verification Protocol.

Enables direct Queen-to-Queen communication with cryptographic provenance
and semantic anomaly detection, bypassing the centralized Second Brain when safe.
"""

import os
import time
import json
import hmac
import hashlib
import logging
from typing import Dict, Any, Tuple

logger = logging.getLogger("synapseos.federation")

FEDERATION_SECRET = os.getenv("FEDERATION_SECRET", "synapseos_federation_default_secret_2026")


def _canonical_payload_bytes(sender_name: str, timestamp: float, payload: Dict[str, Any]) -> bytes:
    """Produces deterministic serialized bytes for HMAC hashing."""
    canonical = {
        "sender": sender_name,
        "timestamp": round(float(timestamp), 3),
        "payload": payload,
    }
    return json.dumps(canonical, sort_keys=True).encode("utf-8")


def sign_request(sender_name: str, payload: Dict[str, Any], secret: str = None) -> Dict[str, Any]:
    """
    Wraps payload with sender name, timestamp, and HMAC-SHA256 signature.
    """
    secret_key = (secret or FEDERATION_SECRET).encode("utf-8")
    now_ts = round(time.time(), 3)
    data_bytes = _canonical_payload_bytes(sender_name, now_ts, payload)
    signature = hmac.new(secret_key, data_bytes, hashlib.sha256).hexdigest()

    return {
        "sender": sender_name,
        "timestamp": now_ts,
        "payload": payload,
        "signature": signature,
    }


def verify_request(signed_payload: Dict[str, Any], max_age_s: float = 30.0, secret: str = None) -> bool:
    """
    Verifies the HMAC signature and timestamp freshness (replay attack defense).
    """
    if not isinstance(signed_payload, dict):
        logger.warning("Federation payload is not a valid dictionary.")
        return False

    required_keys = {"sender", "timestamp", "payload", "signature"}
    if not required_keys.issubset(signed_payload.keys()):
        logger.warning(f"Federation payload missing required fields: {required_keys - signed_payload.keys()}")
        return False

    sender = signed_payload["sender"]
    ts = float(signed_payload["timestamp"])
    payload = signed_payload["payload"]
    signature = signed_payload["signature"]

    # 1. Freshness / Replay defense check
    current_time = time.time()
    age = current_time - ts
    if age < -2.0 or age > max_age_s:
        logger.warning(f"Federation request rejected: expired or clock skew (age: {age:.2f}s > {max_age_s}s)")
        return False

    # 2. Cryptographic signature check
    secret_key = (secret or FEDERATION_SECRET).encode("utf-8")
    expected_bytes = _canonical_payload_bytes(sender, ts, payload)
    expected_sig = hmac.new(secret_key, expected_bytes, hashlib.sha256).hexdigest()

    if not hmac.compare_digest(signature, expected_sig):
        logger.warning(f"Federation signature mismatch from sender '{sender}'. Tampering detected.")
        return False

    return True


def check_payload_trust(payload: Dict[str, Any], expected_topic: str = "open_deals") -> Tuple[bool, str]:
    """
    Semantic-distance & anomaly verification heuristic.
    If the received payload's word count, schema, or content type does not match
    expectations, logs as 'anomalous, falling back to Second Brain'.
    """
    if not isinstance(payload, dict):
        logger.warning("Anomalous: payload is not a dict, falling back to Second Brain")
        return False, "anomalous_non_dict_payload"

    # Inspect text length / word count
    serialized_text = json.dumps(payload)
    words = serialized_text.split()
    word_count = len(words)

    # Heuristic 1: Payload too brief or excessively huge
    if word_count < 4:
        logger.warning(f"Anomalous: payload word count too small ({word_count} words), falling back to Second Brain")
        return False, "anomalous_insufficient_length"

    if word_count > 3000:
        logger.warning(f"Anomalous: payload word count abnormally large ({word_count} words), falling back to Second Brain")
        return False, "anomalous_excessive_length"

    # Heuristic 2: Topic keywords presence
    if expected_topic == "open_deals":
        text_lower = serialized_text.lower()
        deal_keywords = ["deal", "account", "target", "pipeline", "prospect", "overlap", "none", "company"]
        matches = [kw for kw in deal_keywords if kw in text_lower]
        if not matches:
            logger.warning(
                f"Anomalous: no relevant deal keywords found in response for '{expected_topic}', falling back to Second Brain"
            )
            return False, "anomalous_topic_mismatch"

    logger.info(f"Trust check passed: payload verified for expected topic '{expected_topic}'.")
    return True, "verified_trusted"


async def query_sales_for_open_deals(
    query_text: str = "any open deals with overlapping target accounts?",
    mock_mode: bool = True
) -> Dict[str, Any]:
    """
    Direct federation call from Marketing Queen to Sales Queen.
    Demonstrates signed query -> verified execution -> signed response -> trust verification.
    """
    # 1. Marketing signs outbound federation request
    marketing_request = sign_request(
        sender_name="Marketing",
        payload={"query": query_text, "intent": "audience_overlap_check"}
    )
    logger.info(f"[Federation BEFORE] Marketing sent signed request: sender={marketing_request['sender']}, sig={marketing_request['signature'][:12]}...")

    # 2. Sales receives and verifies inbound request
    if not verify_request(marketing_request):
        raise ValueError("Sales Queen rejected incoming federation request: verification failed.")

    # 3. Sales produces deal intelligence response
    sales_data = {
        "open_accounts": ["Kinetix Cloud", "Aura Logic", "Syntropic Systems"],
        "active_stages": ["Proposal Sent", "Technical Validation", "Discovery"],
        "summary": "3 enterprise accounts currently in pipeline with active stakeholder conversations.",
    }
    signed_sales_response = sign_request(sender_name="Sales", payload=sales_data)

    # 4. Marketing verifies Sales's signature
    sig_valid = verify_request(signed_sales_response)
    if not sig_valid:
        logger.warning("[Federation ALERT] Signature verification failed on Sales response!")
        return {
            "status": "failed_signature",
            "fallback": "second_brain",
            "trusted": False,
            "data": None
        }

    # 5. Marketing checks semantic trust / anomaly heuristic
    is_trusted, reason = check_payload_trust(signed_sales_response["payload"], expected_topic="open_deals")
    logger.info(f"[Federation AFTER] Marketing verified Sales response. SigValid={sig_valid}, TrustCheck={is_trusted} ({reason})")

    if not is_trusted:
        return {
            "status": "anomalous_fallback",
            "fallback": "second_brain",
            "trusted": False,
            "data": None
        }

    return {
        "status": "success",
        "sender": signed_sales_response["sender"],
        "trusted": True,
        "signature_valid": sig_valid,
        "anomaly_status": reason,
        "data": signed_sales_response["payload"],
    }
