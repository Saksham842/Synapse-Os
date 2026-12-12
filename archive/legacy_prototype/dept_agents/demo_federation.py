import os
import sys
import time
import asyncio

workspace_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
backend_dir = os.path.join(workspace_dir, "synapseos-mvp", "backend")
sys.path.insert(0, workspace_dir)
sys.path.insert(0, backend_dir)

from dept_agents.federation import (
    sign_request,
    verify_request,
    check_payload_trust,
    query_sales_for_open_deals,
)

print("\n" + "=" * 80)
print(" " * 15 + "LIVE FEDERATION TEST FOR DR. KISHOR SHOW-AND-TELL")
print("=" * 80)

# CASE 1: Happy Path
print("\n[TEST 1] Executing Happy Path (Marketing asks Sales -> Sales signs -> Marketing verifies)")
res = asyncio.run(query_sales_for_open_deals())
print(f" -> Query Status:        {res['status']}")
print(f" -> Signature Valid:     {res['signature_valid']}")
print(f" -> Trust Heuristic:     {res['anomaly_status']}")
print(f" -> Verified Accounts:   {res['data']['open_accounts']}")
assert res['status'] == 'success'
assert res['trusted'] is True

# CASE 2: Tampering Attack
print("\n[TEST 2] Executing Tampering Attack (Adversary modifies payload post-signing)")
orig = {"account": "Enterprise Corp", "deal_value": 250000}
signed = sign_request("Sales", orig)
print(f" -> Original signature: {signed['signature'][:16]}... (Valid: {verify_request(signed)})")

tampered = dict(signed)
tampered["payload"] = {"account": "Enterprise Corp", "deal_value": 99999999}
is_valid = verify_request(tampered)
print(f" -> Tampered payload:    {tampered['payload']}")
print(f" -> Signature Valid?     {is_valid} (REJECTED AS EXPECTED)")
assert is_valid is False

# CASE 3: Replay Attack (Stale Timestamp)
print("\n[TEST 3] Executing Replay Attack (Attacker replays signed message from 60 seconds ago)")
stale_msg = sign_request("Sales", {"account": "Replayed Deal"})
stale_msg["timestamp"] = time.time() - 60.0  # 60s ago (> 30s threshold)
is_fresh = verify_request(stale_msg, max_age_s=30.0)
print(f" -> Message Age:         ~60 seconds")
print(f" -> Signature Fresh?     {is_fresh} (REJECTED AS EXPIRED/REPLAY)")
assert is_fresh is False

# CASE 4: Semantic Anomaly Check
print("\n[TEST 4] Executing Semantic Anomaly Check (Valid signature but irrelevant/suspicious content)")
anomaly_payload = {"status": "ok", "message": "server temperature is normal, memory usage 35 percent"}
is_trusted, reason = check_payload_trust(anomaly_payload, expected_topic="open_deals")
print(f" -> Payload Content:     {anomaly_payload}")
print(f" -> Trust Result:        {is_trusted} (Reason: {reason})")
assert is_trusted is False

print("\n" + "=" * 80)
print(" ALL 4 FEDERATION ADVERSARIAL TESTS PASSED LIVE WITH COMPLETE INTEGRITY")
print("=" * 80 + "\n")
