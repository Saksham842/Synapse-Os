"""Stage 3 FastAPI Operator Console, Morning Digest, and 0-Login Approval API."""

from __future__ import annotations

import difflib
import json
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, StreamingResponse
from pydantic import BaseModel

from src.db import init_db
from src.paths import DEFAULT_DB, DEFAULT_WORKSPACE, ROOT, ensure_toolbox_paths
from src.queen.back_office import run_back_office_queen
from src.queue.cli_queue import approve_item, list_pending, reject_item
from src.subsystems.federation import NonceCache, verify_envelope
from src.subsystems.trust import get_reputation, update_approval_ema

ensure_toolbox_paths()
from ingest_files import ingest_bank_csv, ingest_pdf

app = FastAPI(title="SynapseOS v4.3 Operator Console API", version="4.3.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

UNWIRED_QUEENS = [
    {"id": "sales_queen", "name": "Sales Orchestrator", "workers": 16, "status": "PLANNED / ILLUSTRATIVE NUMBERS"},
    {"id": "deals_queen", "name": "Pipeline Commander", "workers": 17, "status": "PLANNED / ILLUSTRATIVE NUMBERS"},
    {"id": "marketing_queen", "name": "Campaign Director", "workers": 16, "status": "PLANNED / ILLUSTRATIVE NUMBERS"},
    {"id": "operations_queen", "name": "Delivery Master", "workers": 13, "status": "PLANNED / ILLUSTRATIVE NUMBERS"},
    {"id": "intelligence_queen", "name": "Research Nexus", "workers": 12, "status": "PLANNED / ILLUSTRATIVE NUMBERS"},
    {"id": "customer_queen", "name": "Success Orchestrator", "workers": 10, "status": "PLANNED / ILLUSTRATIVE NUMBERS"},
]

PERSONA_MAP = {
    "receipt_scanner": "Maya · Receipt Scanner",
    "expense_reconciler": "Rohan · Expense Reconciler",
    "bank_reconciliation": "Priya · Bank Reconciliation",
}

_PAUSED_PLAYBOOKS: set[str] = set()
_WEBHOOK_NONCE_CACHE = NonceCache(ttl_seconds=30.0)


class DecisionPayload(BaseModel):
    reason: str = "Approved by operator"


class MessagePayload(BaseModel):
    playbook_id: str
    message: str


class PausePayload(BaseModel):
    playbook_id: str
    paused: bool = True


def _load_json(path: Path, default: dict) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def _v2_savings_summary() -> dict:
    ab_v2 = _load_json(ROOT / "benchmarks" / "results" / "ablation_v2.json", {"rungs": []})
    base_usd, routed_usd = 0.0, 0.0
    for r in ab_v2.get("rungs", []):
        if r.get("rung") == "a_baseline_fair":
            base_usd = float(r.get("cost_usd_list_price_estimate", 0.0))
        elif r.get("rung") == "c_plus_tier_routing":
            routed_usd = float(r.get("cost_usd_list_price_estimate", 0.0))
    saved = round(max(0.0, base_usd - routed_usd), 6)
    pct = round((saved / base_usd) * 100.0, 1) if base_usd else 0.0
    return {
        "baseline_usd": base_usd,
        "routed_usd": routed_usd,
        "usd_saved": saved,
        "pct_saved": pct,
        "label": "SYNTHETIC_BENCHMARK_V2_100 · list-price estimate · n=1",
    }


def build_digest(workspace_dir: Path = DEFAULT_WORKSPACE, db_path: Path = DEFAULT_DB) -> dict:
    conn = init_db(db_path)
    pending = list_pending(conn)
    conn.close()

    parsed = _load_json(workspace_dir / "parsed" / "parsed_receipts.json", {"records": []})
    expense = _load_json(workspace_dir / "reconciled" / "expense_matches.json", {"matched": []})
    bank = _load_json(workspace_dir / "reconciled" / "bank_matches.json", {"matched": []})
    sav = _v2_savings_summary()

    return {
        "digest_time": "07:00 AM",
        "benchmark_label": sav["label"],
        "what_came_in": len(parsed.get("records", [])),
        "what_went_out": {
            "expense_matched": len(expense.get("matched", [])),
            "bank_matched": len(bank.get("matched", [])),
        },
        "what_needs_your_yes": len(pending),
        "usd_saved_vs_baseline": sav["usd_saved"],
        "v2_savings": sav,
        "monday_executive_brief": (
            f"Back Office processed {len(parsed.get('records', []))} records at $0.00 toolbox cost; "
            f"{len(expense.get('matched', []))} expense matches, {len(bank.get('matched', []))} bank matches, "
            f"{len(pending)} items awaiting human sign-off. "
            f"v2 savings ({sav['label']}): ${sav['baseline_usd']:.6f} -> ${sav['routed_usd']:.6f} (-{sav['pct_saved']}%)."
        ),
    }


@app.get("/api/overview")
def get_overview() -> dict:
    conn = init_db(DEFAULT_DB)
    pending = list_pending(conn)
    conn.close()
    return {
        "approver_node": "YOU · APPROVER",
        "awaiting_approval": len(pending),
        "active_queen": {
            "id": "back_office_queen",
            "name": "Admin Controller (Back Office)",
            "autonomy_ceiling": "human-assisted",
            "playbooks_active": 3,
            "awaiting_approval": len(pending),
            "status": "LIVE",
        },
        "planned_queens": UNWIRED_QUEENS,
    }


@app.get("/api/console")
def get_console() -> dict:
    conn = init_db(DEFAULT_DB)
    pending = list_pending(conn)
    reps = {pb: get_reputation(conn, pb) for pb in PERSONA_MAP}
    conn.close()

    parsed = _load_json(DEFAULT_WORKSPACE / "parsed" / "parsed_receipts.json", {"records": []})["records"]
    expense = _load_json(DEFAULT_WORKSPACE / "reconciled" / "expense_matches.json", {"matched": []})["matched"]
    bank = _load_json(DEFAULT_WORKSPACE / "reconciled" / "bank_matches.json", {"matched": []})["matched"]

    exp_ids = {m["record_id"] for m in expense}
    bnk_ids = {m["record_id"] for m in bank}
    nightly_match = [
        {
            "record_id": r["record_id"],
            "vendor": r["vendor_normalized"],
            "total": r["total"],
            "expense_matched": r["record_id"] in exp_ids,
            "bank_matched": r["record_id"] in bnk_ids,
        }
        for r in parsed[:25]
    ]

    file_tree = [
        str(p.relative_to(DEFAULT_WORKSPACE)).replace("\\", "/")
        for p in sorted(DEFAULT_WORKSPACE.rglob("*"))
        if p.is_file() and p.name != ".gitkeep"
    ]

    pipeline = [
        {
            "playbook_id": pb,
            "persona_name": PERSONA_MAP[pb],
            "doing_now": "Paused by operator" if pb in _PAUSED_PLAYBOOKS else "Ready ($0.00 toolbox/)",
            "paused": pb in _PAUSED_PLAYBOOKS,
            "reputation_ema": reps[pb],
            "cost_usd": 0.0,
            "hands_off_to": (
                "expense_reconciler" if pb == "receipt_scanner"
                else "bank_reconciliation" if pb == "expense_reconciler"
                else "approval_queue (human-assisted)"
            ),
            "tools_in_use": (
                ["parse_normalize.py", "verify_done_means.py"] if pb == "receipt_scanner"
                else ["exact_match.py", "cost_leak_check.py"] if pb == "expense_reconciler"
                else ["bank_match.py", "recheck_open_items.py"]
            ),
            "stats_3": {
                "processed": len(parsed),
                "matched": len(expense) if pb != "bank_reconciliation" else len(bank),
                "flagged": len(pending),
            },
        }
        for pb in PERSONA_MAP
    ]

    total_recs = len(parsed)
    matched_pct = round((len(bank) / total_recs) * 100.0, 1) if total_recs else 0.0

    sav = _v2_savings_summary()
    return {
        "connected_tools": ["QuickBooks", "Stripe", "Plaid"],
        "autonomy_ceiling": "human-assisted",
        "usd_saved_vs_baseline": sav["usd_saved"],
        "v2_savings": sav,
        "pipeline": pipeline,
        "file_tree": file_tree,
        "nightly_match": nightly_match,
        "nightly_kpi": {
            "total": total_recs,
            "matched": len(bank),
            "open_exceptions": len(pending),
            "matched_pct": matched_pct,
        },
        "asks": pending,
    }


@app.get("/api/digest")
def get_digest() -> dict:
    return build_digest()


@app.get("/api/benchmarks")
def get_benchmarks() -> dict:
    results_dir = ROOT / "benchmarks" / "results"
    return {
        "ablation_v2": _load_json(results_dir / "ablation_v2.json", {}),
        "v4_error_breakdown": _load_json(results_dir / "v4_error_breakdown.json", {}),
        "last_round_evidence": _load_json(results_dir / "last_round_evidence.json", {}),
        "stability_uncapped": _load_json(results_dir / "stability_retest.json", {}),
        "stability_capped": _load_json(results_dir / "stability_retest_capped.json", {}),
    }


@app.post("/api/demo/run-batch")
def demo_run_batch() -> dict:
    summary = run_back_office_queen(workspace_dir=DEFAULT_WORKSPACE, db_path=DEFAULT_DB)
    return {"status": "completed", "summary": summary}


MAX_UPLOAD_BYTES = 10 * 1024 * 1024


@app.post("/api/finance/ingest")
async def finance_ingest(files: list[UploadFile] = File(...)) -> dict:
    dropzone = DEFAULT_WORKSPACE / "inputs" / "dropzone"
    dropzone.mkdir(parents=True, exist_ok=True)
    auto_decided = 0
    escalated = 0
    ingested_files: list[str] = []

    conn = init_db(DEFAULT_DB)
    for uf in files:
        fname = Path(uf.filename or "").name
        ext = Path(fname).suffix.lower()
        if ext not in (".pdf", ".csv"):
            conn.close()
            raise HTTPException(status_code=400, detail=f"Unsupported file type: {fname}")
        content = await uf.read()
        if len(content) > MAX_UPLOAD_BYTES:
            conn.close()
            raise HTTPException(status_code=413, detail=f"File too large: {fname}")
        dest = dropzone / fname
        dest.write_bytes(content)
        ingested_files.append(fname)

        if ext == ".pdf":
            res = ingest_pdf(dest)
            if res["needs_llm_or_human"]:
                escalated += 1
                conn.execute(
                    """
                    INSERT INTO approval_queue (task_id, record_id, severity, defect_tags, autonomy_level, decision)
                    VALUES ('INGEST-DROPZONE', ?, 'HIGH', ?, 'human-assisted', 'pending')
                    """,
                    (res["record_id"], res.get("escalation_reason") or "needs_llm_or_human"),
                )
            else:
                auto_decided += 1
        else:
            ingest_bank_csv(dest)

    pending = len(list_pending(conn))
    conn.commit()
    conn.close()
    return {"files": ingested_files, "auto_decided": auto_decided, "escalated": escalated, "pending_approvals": pending}


@app.post("/api/approval/{item_id}/approve")
def api_approve(item_id: int, body: DecisionPayload) -> dict:
    conn = init_db(DEFAULT_DB)
    approve_item(conn, item_id, reason=body.reason)
    new_rep = update_approval_ema(conn, "expense_reconciler", approved=1)
    conn.close()
    return {"status": "approved", "item_id": item_id, "reputation_ema": new_rep, "ledger_auto_writeback": False}


def _playbook_md_path(playbook_id: str) -> Path:
    return ROOT / "playbooks" / "back_office" / playbook_id / "PLAYBOOK.md"


def _diffs_dir() -> Path:
    return DEFAULT_WORKSPACE / "review" / "playbook_diffs"


def _reject_and_propose(conn, item_id: int, reason: str) -> tuple[Path, float]:
    diff_path = reject_item(
        conn,
        item_id,
        reason=reason,
        playbook_path=_playbook_md_path("expense_reconciler"),
        diffs_dir=_diffs_dir(),
    )
    new_rep = update_approval_ema(conn, "expense_reconciler", approved=0)
    return diff_path, new_rep


@app.post("/api/approval/{item_id}/reject")
def api_reject(item_id: int, body: DecisionPayload) -> dict:
    conn = init_db(DEFAULT_DB)
    diff_path, new_rep = _reject_and_propose(conn, item_id, body.reason)
    conn.close()
    return {"status": "rejected", "item_id": item_id, "diff_path": str(diff_path), "reputation_ema": new_rep}


def _extract_webhook_action(payload: dict) -> tuple[int, str, str]:
    actions = payload.get("actions")
    if isinstance(actions, list) and actions:
        act0 = actions[0]
        action = str(act0.get("action_id", "")).strip().lower()
        val = act0.get("value", "")
        if isinstance(val, str) and val.strip().startswith("{"):
            parsed = json.loads(val)
            item_id = int(parsed["item_id"])
            reason = str(parsed.get("reason") or payload.get("reason") or "").strip()
        else:
            item_id = int(val)
            reason = str(payload.get("reason") or "").strip()
    else:
        item_id = int(payload["item_id"])
        action = str(payload.get("action", "")).strip().lower()
        reason = str(payload.get("reason") or "").strip()
    return item_id, action, reason


@app.post("/api/webhooks/approval-action")
async def webhook_approval_action(request: Request) -> dict:
    envelope = await request.json()
    required_keys = ("sender", "timestamp", "nonce", "payload", "signature")
    if not isinstance(envelope, dict) or not all(k in envelope for k in required_keys):
        raise HTTPException(status_code=401, detail="Missing signed federation envelope fields")

    try:
        ok, status = verify_envelope(envelope, nonce_cache=_WEBHOOK_NONCE_CACHE)
    except (ValueError, KeyError, TypeError) as exc:
        raise HTTPException(status_code=401, detail=f"Signature verification failed: {exc}") from exc

    if not ok:
        if status == "replay_detected":
            raise HTTPException(status_code=409, detail="Replay detected: nonce already used")
        raise HTTPException(status_code=401, detail=f"Rejected webhook: {status}")

    try:
        item_id, action, reason = _extract_webhook_action(envelope["payload"])
    except (KeyError, ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=f"Malformed webhook action payload: {exc}") from exc

    if action not in ("approve", "reject"):
        raise HTTPException(status_code=400, detail=f"Unsupported action: {action}")

    conn = init_db(DEFAULT_DB)
    try:
        if action == "approve":
            approve_item(conn, item_id, reason=reason or "Approved via 0-Login webhook")
            new_rep = update_approval_ema(conn, "expense_reconciler", approved=1)
            return {
                "status": "approved",
                "item_id": item_id,
                "reputation_ema": new_rep,
                "ledger_auto_writeback": False,
            }
        if not reason:
            raise HTTPException(status_code=400, detail="Reject action requires a non-empty reason")
        diff_path, new_rep = _reject_and_propose(conn, item_id, reason)
        return {
            "status": "rejected",
            "item_id": item_id,
            "diff_path": str(diff_path),
            "reputation_ema": new_rep,
            "auto_applied": False,
        }
    finally:
        conn.close()


@app.post("/api/queen/pause")
def api_pause(body: PausePayload) -> dict:
    if body.playbook_id not in PERSONA_MAP:
        raise HTTPException(status_code=404, detail="Unknown playbook_id")
    if body.paused:
        _PAUSED_PLAYBOOKS.add(body.playbook_id)
    else:
        _PAUSED_PLAYBOOKS.discard(body.playbook_id)
    return {"playbook_id": body.playbook_id, "paused": body.playbook_id in _PAUSED_PLAYBOOKS}


@app.post("/api/queen/message")
def api_message(body: MessagePayload) -> dict:
    if body.playbook_id not in PERSONA_MAP:
        raise HTTPException(status_code=404, detail="Unknown playbook_id")
    pb_path = _playbook_md_path(body.playbook_id)
    orig = pb_path.read_text(encoding="utf-8").splitlines(keepends=True)
    proposed = list(orig) + [f"\n- **Operator Instruction:** {body.message}\n"]
    diff_text = "".join(difflib.unified_diff(orig, proposed, fromfile=str(pb_path), tofile=f"{pb_path} (proposed)"))
    diffs_dir = _diffs_dir()
    diffs_dir.mkdir(parents=True, exist_ok=True)
    diff_file = diffs_dir / f"msg_{body.playbook_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.patch"
    diff_file.write_text(diff_text, encoding="utf-8")
    return {"status": "diff_proposed", "playbook_id": body.playbook_id, "diff_path": str(diff_file)}


@app.get("/api/telemetry/stream")
def telemetry_stream() -> StreamingResponse:
    def _gen():
        d = build_digest()
        payload = json.dumps({"event": "telemetry_snapshot", "awaiting_approval": d["what_needs_your_yes"], "usd_saved": d["usd_saved_vs_baseline"]})
        yield f"data: {payload}\n\n"

    return StreamingResponse(_gen(), media_type="text/event-stream")


@app.get("/api/approval/{item_id}/webhook-payload")
def get_webhook_payload(item_id: int) -> dict:
    conn = init_db(DEFAULT_DB)
    rows = [r for r in list_pending(conn) if r["id"] == item_id]
    conn.close()
    if not rows:
        raise HTTPException(status_code=404, detail="Pending approval item not found")
    r = rows[0]
    approve_url = f"http://127.0.0.1:8000/approve/{r['id']}"
    return {
        "item_id": r["id"],
        "slack_block_kit": {
            "text": f"Approval Required: {r['record_id']} ({r['severity']})",
            "blocks": [
                {"type": "section", "text": {"type": "mrkdwn", "text": f"*{r['record_id']}* · `{r['severity']}` · tags: `{r['defect_tags']}`"}},
                {"type": "actions", "elements": [{"type": "button", "text": {"type": "plain_text", "text": "Open 0-Login Card"}, "url": approve_url}]},
            ],
        },
        "email_html": f"<p><strong>{r['record_id']}</strong> ({r['severity']}) — {r['defect_tags']}. <a href='{approve_url}'>Review &amp; Approve</a></p>",
    }


@app.get("/approve/{item_id}", response_class=HTMLResponse)
def zero_login_card(item_id: int) -> str:
    conn = init_db(DEFAULT_DB)
    rows = [r for r in list_pending(conn) if r["id"] == item_id]
    conn.close()
    if not rows:
        return f"<html><body><h2>Item #{item_id} already resolved or not found.</h2></body></html>"
    r = rows[0]
    return (
        "<html><body style='font-family:sans-serif;background:#0B0D12;color:#E6EDF3;padding:24px'>"
        f"<h2>0-Login Approval Card #{r['id']}</h2>"
        f"<p><strong>Record:</strong> {r['record_id']} | <strong>Severity:</strong> {r['severity']}</p>"
        f"<p><strong>Defect Tags:</strong> {r['defect_tags']} | <strong>Ceiling:</strong> {r['autonomy_ceiling'] if 'autonomy_ceiling' in r else r['autonomy_level']}</p>"
        f"<form method='post' action='/api/approval/{r['id']}/approve'><button type='submit'>Approve</button></form>"
        "</body></html>"
    )
