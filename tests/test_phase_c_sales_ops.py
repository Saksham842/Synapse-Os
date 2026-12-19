"""Phase-C TDD Tests: Office #2 Sales Ops Queen, Playbooks, Ceiling, and Hold-Out."""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_sales_workspace_and_doctor_six_playbooks() -> None:
    ws = ROOT / "workspace" / "sales-ops"
    rules = ws / "company" / "rules.md"
    assert rules.exists()
    text = rules.read_text(encoding="utf-8").lower()
    assert "never auto-send" in text
    assert "10%" in text
    assert "msa" in text or "legal" in text
    assert "decision-maker" in text
    assert "duplicate" in text

    for sub in ("inputs", "qualified", "proposals", "crm_flags", "review/playbook_diffs"):
        assert (ws / sub).is_dir()

    from scripts.doctor import check_playbooks

    report = check_playbooks()
    assert report["ok"] is True
    for name in (
        "receipt_scanner",
        "expense_reconciler",
        "bank_reconciliation",
        "lead_qualifier",
        "proposal_drafter",
        "crm_hygiene",
    ):
        assert name in report["playbooks"]
        assert report["playbooks"][name]["ok"] is True


def test_sales_fixtures_deterministic_and_holdout(tmp_path: Path) -> None:
    from scripts.generate_sales_fixtures import generate_sales_fixtures

    out1 = tmp_path / "run1"
    out2 = tmp_path / "run2"
    r1 = generate_sales_fixtures(seed=42, output_dir=out1)
    r2 = generate_sales_fixtures(seed=42, output_dir=out2)

    assert r1["v1_count"] == 60
    assert r1["holdout_count"] == 30
    assert (out1 / "sales_v1.json").read_text(encoding="utf-8") == (out2 / "sales_v1.json").read_text(encoding="utf-8")
    assert (out1 / "sales_holdout.json").read_text(encoding="utf-8") == (out2 / "sales_holdout.json").read_text(encoding="utf-8")

    v1 = json.loads((out1 / "sales_v1.json").read_text(encoding="utf-8"))
    hold = json.loads((out1 / "sales_holdout.json").read_text(encoding="utf-8"))
    assert v1["benchmark"] == "SYNTHETIC_SALES_V1_60"
    assert hold["benchmark"] == "SYNTHETIC_SALES_HOLDOUT_30"


def test_lead_qualifier_fail_closed() -> None:
    from playbooks.sales_ops.lead_qualifier.toolbox.score_lead import score_lead

    clean = score_lead(
        {
            "record_id": "SL-1",
            "company": "Acme Manufacturing",
            "email": "vp.ops@acmemfg.com",
            "domain": "acmemfg.com",
            "company_size": 120,
            "budget_usd": 45000,
            "industry": "Manufacturing",
            "inbound_note": "Requesting standard annual quote",
        }
    )
    assert clean["needs_llm_or_human"] is False
    assert clean["qualified"] is True
    assert clean["llm_cost_usd"] == 0.0

    personal = score_lead(
        {
            "record_id": "SL-2",
            "company": "Freelance Co",
            "email": "alex@gmail.com",
            "domain": "gmail.com",
            "company_size": 100,
            "budget_usd": 30000,
            "industry": "Manufacturing",
            "inbound_note": "Need pricing",
        }
    )
    assert personal["needs_llm_or_human"] is True


def test_proposal_drafter_discount_cap_and_custom_terms() -> None:
    from playbooks.sales_ops.proposal_drafter.toolbox.assemble_quote import assemble_quote

    ok = assemble_quote(
        {
            "record_id": "PQ-1",
            "sku": "SYNAPSE_PRO_ANNUAL",
            "seats": 10,
            "discount_pct": 8.0,
            "currency": "USD",
            "terms_note": "Standard Terms",
        }
    )
    assert ok["needs_llm_or_human"] is False
    assert ok["auto_send"] is False
    assert ok["total_usd"] > 0

    over_cap = assemble_quote(
        {
            "record_id": "PQ-2",
            "sku": "SYNAPSE_PRO_ANNUAL",
            "seats": 10,
            "discount_pct": 15.0,
            "currency": "USD",
            "terms_note": "Standard Terms",
        }
    )
    assert over_cap["needs_llm_or_human"] is True
    assert "discount_gt_10pct" in over_cap["defect_tags"]

    custom_msa = assemble_quote(
        {
            "record_id": "PQ-3",
            "sku": "SYNAPSE_PRO_ANNUAL",
            "seats": 10,
            "discount_pct": 5.0,
            "currency": "USD",
            "terms_note": "Requires custom MSA liability cap",
        }
    )
    assert custom_msa["needs_llm_or_human"] is True
    assert "custom_legal_terms" in custom_msa["defect_tags"]


def test_crm_hygiene_flags_stale_missing_next_step_and_duplicates() -> None:
    from playbooks.sales_ops.crm_hygiene.toolbox.detect_crm_issues import detect_crm_issues

    res = detect_crm_issues(
        [
            {
                "record_id": "CRM-1",
                "account": "Northwind Logistics",
                "contact_email": "dana@northwind.com",
                "days_since_activity": 21,
                "next_step": "",
                "decision_maker": "Dana Lee",
            },
            {
                "record_id": "CRM-2",
                "account": "Northwind Logistics",
                "contact_email": "dana@northwind.com",
                "days_since_activity": 3,
                "next_step": "Send MSA",
                "decision_maker": "",
            },
        ]
    )
    tags = {t for f in res["flags"] for t in f["defect_tags"]}
    assert "stale_deal_gt_14d" in tags
    assert "missing_next_step" in tags
    assert "duplicate_crm_account" in tags
    assert "missing_decision_maker" in tags
    assert all(f["confidence"] >= 0.80 for f in res["flags"])


def test_sales_ops_queen_runner_ceiling_and_holdout_zero_confident_wrong(tmp_path: Path) -> None:
    from scripts.generate_sales_fixtures import generate_sales_fixtures
    from src.queen.sales_ops import run_sales_ops_queen

    ws = tmp_path / "sales-ops"
    for sub in ("inputs", "qualified", "proposals", "crm_flags", "review/playbook_diffs"):
        (ws / sub).mkdir(parents=True, exist_ok=True)
    generate_sales_fixtures(seed=42, output_dir=ws / "inputs")
    db_path = tmp_path / "sales.db"

    with pytest.raises(ValueError):
        run_sales_ops_queen(workspace_dir=ws, db_path=db_path, max_retries=3)

    summary = run_sales_ops_queen(workspace_dir=ws, db_path=db_path, max_retries=2)
    assert summary["autonomy_level"] == "human-assisted"
    assert summary["queen_id"] == "sales_ops"
    assert summary["v1_confident_wrong"] == 0
    assert summary["holdout_confident_wrong"] == 0
    assert summary["holdout_escalation_recall"] >= 0.90

    conn = sqlite3.connect(db_path)
    rows = conn.execute("SELECT queen_id, autonomy_level FROM approval_queue").fetchall()
    assert len(rows) > 0
    assert all(q == "sales_ops" and a == "human-assisted" for q, a in rows)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO approval_queue (queen_id, task_id, record_id, severity, defect_tags, autonomy_level) "
            "VALUES ('sales_ops', 'T1', 'R1', 'HIGH', 'test', 'autonomous')"
        )
    conn.close()
