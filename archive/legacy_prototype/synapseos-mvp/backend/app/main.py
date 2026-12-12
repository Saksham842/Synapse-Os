import asyncio
import logging
from contextlib import asynccontextmanager
from typing import List
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.models import (
    AllocationRequest,
    AllocationResponse,
    OutcomeReportRequest,
    SalesRunRequest,
    Queen
)
from app.allocator import compare_allocations
from app.reputation import (
    get_reputation,
    update_reputation,
    list_reputations,
    reset_all_reputations
)
from app.simulator import simulator
from app.agents.sales_queen import sales_queen

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("synapseos.api")


class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket client connected. Total clients: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"WebSocket client disconnected. Remaining: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        for connection in list(self.active_connections):
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.warning(f"Failed to send to client, disconnecting: {e}")
                self.disconnect(connection)


manager = ConnectionManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Wire simulator broadcast
    simulator.broadcast_callback = manager.broadcast
    # Start simulation loop in background
    sim_task = asyncio.create_task(simulator.run_loop())
    logger.info("SynapseOS Allocator Backend Initialized.")
    yield
    simulator.stop()
    sim_task.cancel()
    try:
        await sim_task
    except asyncio.CancelledError:
        pass
    logger.info("SynapseOS Allocator Backend Shutdown.")


app = FastAPI(
    title="SynapseOS Resource Allocator API",
    description="Nash Bargaining CPU Allocation & Trust Verification Layer",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "SynapseOS Allocator", "simulator_running": simulator.is_running}


@app.post("/allocate", response_model=AllocationResponse)
def allocate_resources(request: AllocationRequest):
    """
    Computes CPU-cycle resource allocation using Nash Bargaining Solution,
    and returns comparative benchmarks against Equal Split and FCFS baselines.
    Reputation scores are applied automatically to discount effective priority.
    """
    # Enrich queens with current reputation if not already supplied
    queens_with_rep = []
    for q in request.queens:
        rep = q.reputation if q.reputation is not None else get_reputation(q.name)
        queens_with_rep.append(Queen(
            name=q.name,
            V=q.V,
            W=q.W,
            D=q.D,
            reputation=rep
        ))

    return compare_allocations(
        F_max=request.F_max,
        queens=queens_with_rep,
        w1=request.w1,
        w2=request.w2,
        w3=request.w3
    )


@app.post("/report_outcome")
def report_outcome(request: OutcomeReportRequest):
    """
    Records an agent's realized outcome against its claimed value.
    Updates the Queen's reputation score via R(t+1) = alpha * R(t) + (1-alpha)*accuracy.
    """
    new_score = update_reputation(
        queen_name=request.queen_name,
        claimed_value=request.claimed_value,
        actual_value=request.actual_value,
        alpha=request.alpha or 0.9
    )
    return {
        "status": "success",
        "queen_name": request.queen_name,
        "new_reputation": new_score,
        "claimed_value": request.claimed_value,
        "actual_value": request.actual_value
    }


@app.get("/reputation")
def get_all_reputations():
    return {"reputations": list_reputations()}


@app.post("/reputation/reset")
def reset_reputations():
    reset_all_reputations()
    return {"status": "reset_complete"}


@app.get("/simulation/latest")
def get_latest_simulation():
    if not simulator.history:
        return simulator.tick()
    return simulator.history[-1]


@app.get("/simulation/history")
def get_simulation_history():
    return {"rounds": list(simulator.history)}


@app.post("/simulation/weights")
def update_simulation_weights(w1: float = 1.0, w2: float = 0.01, w3: float = 2.0):
    simulator.set_weights(w1, w2, w3)
    return {"status": "updated", "weights": {"w1": w1, "w2": w2, "w3": w3}}


@app.post("/agents/sales/run")
async def run_sales_agent(request: SalesRunRequest):
    """
    Executes a real goal for the Sales Queen (Lead Scraper + Outbound Drafter workers)
    under game-theoretic Nash allocation constraints.
    Returns generated leads, emails, telemetry, and allocation details.
    """
    result = await sales_queen.run_sales_goal(
        goal=request.goal,
        target_desc=request.target_desc,
        num_leads=request.num_leads,
        deadline_s=request.deadline_s,
        forced_f_max=request.forced_f_max,
    )
    # Broadcast agent run completion event over WebSocket so dashboard updates in real time
    await manager.broadcast({
        "type": "agent_run",
        "agent": "Sales",
        "mode": result["mode"],
        "elapsed_seconds": result["elapsed_seconds"],
        "tokens_used": result["tokens_used"],
        "allocation": result["allocation"],
    })
    return result


@app.get("/agents/sales/status")
def get_sales_agent_status():
    """
    Returns the Sales Queen's operational status and most recent run mode ('live' vs 'mock').
    """
    return {
        "department": "Sales",
        "status": "ready",
        "last_run_mode": sales_queen.last_run_mode,
        "last_run_telemetry": sales_queen.last_run_telemetry,
    }



@app.get("/history/recent")
def get_recent_history(n: int = 10):
    """
    Returns the last n rounds of department allocations and execution telemetry
    persisted in dept_agents/history.db.
    """
    from dept_agents.history import get_recent_rounds
    rows = get_recent_rounds(n=n)
    return {"rounds": rows}


@app.get("/history/workers")
def get_history_worker_outputs(round_id: str, department: str = None):
    """
    Returns worker outputs for a specific round and department from history.db.
    """
    from dept_agents.history import get_worker_outputs
    outputs = get_worker_outputs(round_id=round_id)
    if department:
        outputs = [w for w in outputs if w["department"].lower() == department.lower()]
    return {"round_id": round_id, "department": department, "worker_outputs": outputs}


@app.post("/federation/demo")
async def run_federation_demo_endpoint():
    """
    Executes live federation scenarios:
    1. Happy Path (Marketing <-> Sales direct verified call)
    2. Tampering Attack (HMAC signature mismatch)
    3. Replay Attack (Stale timestamp rejected)
    4. Semantic Anomaly Check (Off-topic payload flagged for fallback)
    """
    import time
    from dept_agents.federation import (
        sign_request,
        verify_request,
        check_payload_trust,
        query_sales_for_open_deals,
    )

    # Scenario 1: Happy Path
    happy_res = await query_sales_for_open_deals()

    # Scenario 2: Tampering
    orig_payload = {"account": "Enterprise Corp", "deal_value": 250000}
    signed_pkg = sign_request("Sales", orig_payload)
    tampered_pkg = dict(signed_pkg)
    tampered_pkg["payload"] = {"account": "Enterprise Corp", "deal_value": 99999999}
    tamper_valid = verify_request(tampered_pkg)

    # Scenario 3: Replay
    stale_pkg = sign_request("Sales", {"account": "Replayed Deal"})
    stale_pkg["timestamp"] = time.time() - 60.0
    stale_valid = verify_request(stale_pkg, max_age_s=30.0)

    # Scenario 4: Semantic Anomaly
    anomaly_payload = {"status": "ok", "message": "server temperature is normal, memory usage 35 percent"}
    is_trusted, anomaly_reason = check_payload_trust(anomaly_payload, expected_topic="open_deals")

    scenarios = [
        {
            "id": "happy_path",
            "name": "Legitimate Signed Federation",
            "sender": "Sales",
            "receiver": "Marketing",
            "passed": bool(happy_res.get("trusted") and happy_res.get("signature_valid")),
            "result": "verified_trusted",
            "signature_valid": happy_res.get("signature_valid", True),
            "rejection_reason": None,
            "details": "Direct Queen-to-Queen HMAC-SHA256 authenticated exchange without Second Brain mediator.",
            "data": happy_res.get("data"),
        },
        {
            "id": "tampered",
            "name": "Tampered Payload Defense",
            "sender": "Sales (Attacked in transit)",
            "receiver": "Marketing",
            "passed": not tamper_valid,
            "result": "signature_rejected",
            "signature_valid": False,
            "rejection_reason": "HMAC digest check failed: payload modified after signing.",
            "details": "Attacker altered 'deal_value' from $250k to $99M. Cryptographic verification rejected packet.",
            "data": None,
        },
        {
            "id": "replay",
            "name": "Replay Attack Defense",
            "sender": "Adversary (Replayed packet)",
            "receiver": "Marketing",
            "passed": not stale_valid,
            "result": "expired_rejected",
            "signature_valid": False,
            "rejection_reason": "Expired timestamp: packet age (60.0s) > 30.0s TTL limit.",
            "details": "Attacker attempted to replay a genuine historical response. Freshness check discarded packet.",
            "data": None,
        },
        {
            "id": "anomaly",
            "name": "Semantic Anomaly Heuristic",
            "sender": "Sales (Compromised/Degraded)",
            "receiver": "Marketing",
            "passed": not is_trusted,
            "result": "anomaly_fallback",
            "signature_valid": True,
            "rejection_reason": "Topic divergence: zero deal/account keywords found.",
            "details": "Payload had valid signature but contained server metrics instead of deal pipeline. Safely fell back to Second Brain.",
            "data": None,
        },
    ]

    return {
        "status": "success",
        "timestamp": time.time(),
        "all_passed": all(s["passed"] for s in scenarios),
        "scenarios": scenarios,
    }


@app.post("/coalition/run")
async def trigger_coalition_run(f_max: float = 48.0):
    """
    Triggers a live cooperative Nash Bargaining round across all 7 Queens
    and persists results to history.db.
    """
    from dept_agents.coalition import run_coalition_round
    res = await run_coalition_round(F_max=f_max)
    return res


@app.get("/queens/status")
def get_all_queens_status():
    """
    Returns status, latest f_i, reputation, and worker counts for all 7 Queens.
    """
    from dept_agents.history import get_recent_rounds
    from dept_agents.agents import ALL_QUEENS
    latest_rounds = get_recent_rounds(n=1)
    alloc_map = {r["department"]: r for r in latest_rounds}

    queens_data = []
    for q in ALL_QUEENS:
        r = alloc_map.get(q.department_name, {})
        rep = get_reputation(q.department_name)
        queens_data.append({
            "name": q.department_name,
            "f_i": r.get("f_i_granted", 0.0),
            "reputation": rep,
            "workers_count": 3,
            "mode": r.get("mode", "mock"),
            "tokens_last": r.get("tokens_actual", 0),
        })
    return {"queens": queens_data}


@app.websocket("/ws/live")
async def websocket_live_feed(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        # Immediately send latest round on connect if available
        if simulator.history:
            await websocket.send_json(simulator.history[-1])
        while True:
            # Keep connection alive; accept optional messages (e.g., ping or client weight overrides)
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket exception: {e}")
        manager.disconnect(websocket)
