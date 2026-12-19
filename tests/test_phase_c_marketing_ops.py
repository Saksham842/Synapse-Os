"""Phase-C TDD Tests: Office #3 Marketing Swarm Queen, 9-Playbook Doctor, and Hold-Out."""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_marketing_workspace_and_doctor_nine_playbooks() -> None:
    ws = ROOT / "workspace" / "marketing-ops"
    rules = ws / "company" / "rules.md"
    assert rules.exists()
    text = rules.read_text(encoding="utf-8").lower()
    assert "never auto-publish" in text
    assert "competitor" in text
    assert "pricing" in text
    assert "brand-voice" in text or "brand voice" in text

    for sub in ("inputs", "audits", "briefs", "attribution", "review/playbook_diffs"):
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
        "seo_geo_auditor",
        "content_brief_builder",
        "campaign_attribution",
    ):
        assert name in report["playbooks"]
        assert report["playbooks"][name]["ok"] is True


def test_marketing_fixtures_deterministic_and_holdout(tmp_path: Path) -> None:
    from scripts.generate_marketing_fixtures import generate_marketing_fixtures

    out1 = tmp_path / "m1"
    out2 = tmp_path / "m2"
    r1 = generate_marketing_fixtures(seed=42, output_dir=out1)
    r2 = generate_marketing_fixtures(seed=42, output_dir=out2)

    assert r1["v1_count"] == 60
    assert r1["holdout_count"] == 30
    assert (out1 / "marketing_v1.json").read_text(encoding="utf-8") == (out2 / "marketing_v1.json").read_text(encoding="utf-8")
    assert (out1 / "marketing_holdout.json").read_text(encoding="utf-8") == (out2 / "marketing_holdout.json").read_text(encoding="utf-8")

    v1 = json.loads((out1 / "marketing_v1.json").read_text(encoding="utf-8"))
    hold = json.loads((out1 / "marketing_holdout.json").read_text(encoding="utf-8"))
    assert v1["benchmark"] == "SYNTHETIC_MARKETING_V1_60"
    assert hold["benchmark"] == "SYNTHETIC_MARKETING_HOLDOUT_30"


def test_seo_geo_auditor_fail_closed() -> None:
    from playbooks.marketing_ops.seo_geo_auditor.toolbox.audit_page import audit_page

    clean = audit_page(
        {
            "record_id": "MKT-1",
            "url": "https://synapseos.example/finance-ops",
            "title": "Finance Ops Reconciliation Automation Guide",
            "meta_description": "Deterministic invoice matching and bank reconciliation with human-assisted approval queues for SMBs.",
            "h1_count": 1,
            "broken_links": 0,
            "has_json_ld": True,
            "has_canonical": True,
            "has_geo_answer_block": True,
        }
    )
    assert clean["needs_llm_or_human"] is False
    assert clean["llm_cost_usd"] == 0.0

    spoofed = audit_page(
        {
            "record_id": "MKT-2",
            "url": "https://syn\u0430pseos.example/finance-ops",
            "title": "Finance Ops Guide",
            "meta_description": "Deterministic invoice matching and bank reconciliation with human-assisted approval queues for SMBs.",
            "h1_count": 1,
            "broken_links": 0,
            "has_json_ld": True,
            "has_canonical": False,
            "has_geo_answer_block": True,
        }
    )
    assert spoofed["needs_llm_or_human"] is True
    assert "non_ascii_spoofed_domain" in spoofed["defect_tags"]
    assert "missing_canonical_tag" in spoofed["defect_tags"]


def test_content_brief_builder_fail_closed() -> None:
    from playbooks.marketing_ops.content_brief_builder.toolbox.build_outline import build_outline

    clean = build_outline(
        {
            "record_id": "CB-1",
            "topic": "invoice reconciliation",
            "keyword": "automated invoice matching",
            "brief_note": "Standard educational outline",
        }
    )
    assert clean["needs_llm_or_human"] is False
    assert clean["auto_publish"] is False

    claim = build_outline(
        {
            "record_id": "CB-2",
            "topic": "invoice reconciliation",
            "keyword": "automated invoice matching",
            "brief_note": "Claim we are 10x faster than AcmeERP at $49/mo",
        }
    )
    assert claim["needs_llm_or_human"] is True
    assert "unverified_competitor_claim" in claim["defect_tags"] or "unapproved_pricing_mention" in claim["defect_tags"]


def test_campaign_attribution_read_only_join() -> None:
    from playbooks.marketing_ops.campaign_attribution.toolbox.attribute_utm import attribute_utm

    sales_qualified = [{"record_id": "SALES-V1-001", "account": "Acme Mfg", "budget_usd": 45000}]
    clean = attribute_utm(
        {
            "record_id": "UTM-1",
            "utm_source": "linkedin",
            "utm_medium": "paid_social",
            "utm_campaign": "q4_finance_ops",
            "touch_count": 1,
            "sales_record_id": "SALES-V1-001",
        },
        sales_qualified=sales_qualified,
    )
    assert clean["needs_llm_or_human"] is False
    assert clean["attributed_budget_usd"] == 45000

    multi = attribute_utm(
        {
            "record_id": "UTM-2",
            "utm_source": "google",
            "utm_medium": "cpc",
            "utm_campaign": "q4",
            "touch_count": 3,
            "sales_record_id": "SALES-V1-001",
        },
        sales_qualified=sales_qualified,
    )
    assert multi["needs_llm_or_human"] is True
    assert "multi_touch_attribution" in multi["defect_tags"]


def test_marketing_queen_runner_ceiling_and_holdout(tmp_path: Path) -> None:
    from scripts.generate_marketing_fixtures import generate_marketing_fixtures
    from src.queen.marketing_ops import run_marketing_ops_queen

    ws = tmp_path / "marketing-ops"
    for sub in ("inputs", "audits", "briefs", "attribution", "review/playbook_diffs"):
        (ws / sub).mkdir(parents=True, exist_ok=True)
    generate_marketing_fixtures(seed=42, output_dir=ws / "inputs")

    sales_qual = tmp_path / "qualified_leads.json"
    sales_payload = json.dumps({"records": [{"record_id": "SALES-V1-001", "budget_usd": 45000}]})
    sales_qual.write_text(sales_payload, encoding="utf-8")
    db_path = tmp_path / "mkt.db"

    with pytest.raises(ValueError):
        run_marketing_ops_queen(workspace_dir=ws, db_path=db_path, sales_qualified_path=sales_qual, max_retries=3)

    summary = run_marketing_ops_queen(workspace_dir=ws, db_path=db_path, sales_qualified_path=sales_qual, max_retries=2)
    assert summary["autonomy_level"] == "human-assisted"
    assert summary["queen_id"] == "marketing_ops"
    assert summary["v1_confident_wrong"] == 0
    assert summary["holdout_confident_wrong"] == 0
    assert summary["holdout_escalation_recall"] >= 0.90
    # Strictly read-only on sales-ops qualified file
    assert sales_qual.read_text(encoding="utf-8") == sales_payload

    conn = sqlite3.connect(db_path)
    rows = conn.execute("SELECT queen_id, autonomy_level FROM approval_queue").fetchall()
    assert len(rows) > 0
    assert all(q == "marketing_ops" and a == "human-assisted" for q, a in rows)
    conn.close()
