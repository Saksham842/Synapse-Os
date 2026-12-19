"""Live 3-Queen Coordinator: shared USD/token Nash Allocator, Bid-Honesty EMA, and HMAC handoffs."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from src.db import init_db
from src.paths import DEFAULT_DB, DEFAULT_WORKSPACE
from src.queen.back_office import run_back_office_queen
from src.queen.marketing_ops import DEFAULT_MARKETING_WORKSPACE, run_marketing_ops_queen
from src.queen.sales_ops import DEFAULT_SALES_WORKSPACE, run_sales_ops_queen
from src.subsystems.allocator import WorkloadBid, solve_nash_usd_allocation
from src.subsystems.federation import NonceCache, sign_envelope, verify_envelope
from src.subsystems.trust import get_bid_honesty, get_reputation, update_bid_honesty_ema

_HANDOFF_NONCE_CACHE = NonceCache(ttl_seconds=30.0)


def sign_cross_queen_handoff(
    sender_queen: str,
    target_queen: str,
    payload: dict,
    secret: str | None = None,
) -> dict:
    return sign_envelope(
        sender=sender_queen,
        payload={"target_queen": target_queen, "data": payload},
        secret=secret,
    )


def verify_cross_queen_handoff(
    envelope: dict,
    secret: str | None = None,
    nonce_cache: NonceCache | None = None,
) -> tuple[bool, str]:
    cache = _HANDOFF_NONCE_CACHE if nonce_cache is None else nonce_cache
    return verify_envelope(envelope, secret=secret, nonce_cache=cache)


def run_multi_queen_cycle(
    f_max: float = 55.0,
    db_path: Path = DEFAULT_DB,
    back_office_ws: Path = DEFAULT_WORKSPACE,
    sales_ws: Path = DEFAULT_SALES_WORKSPACE,
    marketing_ws: Path = DEFAULT_MARKETING_WORKSPACE,
    claimed_values: dict[str, float] | None = None,
    handoff_secret: str = "synapseos-3queen-handoff",
    nonce_cache: NonceCache | None = None,
) -> dict:
    claims = claimed_values or {"back_office": 100.0, "sales_ops": 60.0, "marketing_ops": 60.0}
    conn = init_db(db_path)

    queen_playbooks = {
        "back_office": ("receipt_scanner", "expense_reconciler", "bank_reconciliation"),
        "sales_ops": ("lead_qualifier", "proposal_drafter", "crm_hygiene"),
        "marketing_ops": ("seo_geo_auditor", "content_brief_builder", "campaign_attribution"),
    }
    work_tokens = {"back_office": 280.0, "sales_ops": 180.0, "marketing_ops": 160.0}
    deadlines = {"back_office": 12.0, "sales_ops": 10.0, "marketing_ops": 10.0}

    bids: list[WorkloadBid] = []
    trust_snapshot: dict[str, dict] = {}
    for qid, pbs in queen_playbooks.items():
        r_approve = sum(get_reputation(conn, pb) for pb in pbs) / len(pbs)
        r_honesty = get_bid_honesty(conn, qid)
        v_claimed = float(claims.get(qid, 50.0))
        bids.append(
            WorkloadBid(
                name=qid,
                v_claimed=v_claimed,
                work_tokens=work_tokens[qid],
                deadline_sec=deadlines[qid],
                f_min=5.0,
                r_score=r_approve * r_honesty,
            )
        )
        trust_snapshot[qid] = {
            "r_approve": round(r_approve, 6),
            "r_honesty_before": round(r_honesty, 6),
            "v_claimed": v_claimed,
        }

    alloc = solve_nash_usd_allocation(bids, f_max=f_max)

    # Execute Back Office and Sales Ops concurrently, then verify signed Sales -> Marketing handoff
    with ThreadPoolExecutor(max_workers=2) as pool:
        fut_bo = pool.submit(run_back_office_queen, workspace_dir=back_office_ws, db_path=db_path)
        fut_so = pool.submit(run_sales_ops_queen, workspace_dir=sales_ws, db_path=db_path)
        bo_res = fut_bo.result()
        so_res = fut_so.result()

    handoff_env = sign_cross_queen_handoff(
        "sales_ops",
        "marketing_ops",
        {"task_id": so_res["task_id"], "auto_decided": so_res["auto_decided"]},
        secret=handoff_secret,
    )
    handoff_ok, handoff_status = verify_cross_queen_handoff(handoff_env, secret=handoff_secret, nonce_cache=nonce_cache)
    if not handoff_ok:
        conn.close()
        raise RuntimeError(f"Cross-Queen handoff verification failed: {handoff_status}")

    mk_res = run_marketing_ops_queen(
        workspace_dir=marketing_ws,
        db_path=db_path,
        sales_qualified_path=sales_ws / "qualified" / "qualified_leads.json",
    )

    realized = {
        "back_office": float(bo_res["bank_matched"]),
        "sales_ops": float(so_res["auto_decided"]),
        "marketing_ops": float(mk_res["auto_decided"]),
    }
    for qid, v_act in realized.items():
        new_h = update_bid_honesty_ema(conn, qid, v_claimed=trust_snapshot[qid]["v_claimed"], v_actual=v_act)
        trust_snapshot[qid]["v_actual"] = v_act
        trust_snapshot[qid]["r_honesty_after"] = new_h

    conn.close()
    return {
        "f_max": f_max,
        "allocator": alloc,
        "trust": trust_snapshot,
        "handoff_verified": handoff_ok,
        "queens": {"back_office": bo_res, "sales_ops": so_res, "marketing_ops": mk_res},
    }
