"""Deterministic Synthetic Marketing Ops Fixture & Hold-Out Generator."""

from __future__ import annotations

import json
import random
from pathlib import Path

TOPICS = [
    ("invoice reconciliation", "automated invoice matching"),
    ("bank reconciliation", "bank feed reconciliation"),
    ("expense matching", "deterministic receipt parsing"),
    ("finance ops automation", "finance ops governance"),
    ("human-in-the-loop ai", "approval queue workflow"),
]


def generate_marketing_fixtures(
    seed: int = 42,
    output_dir: Path = Path("workspace/marketing-ops/inputs"),
) -> dict:
    rng = random.Random(seed)
    output_dir.mkdir(parents=True, exist_ok=True)

    v1_records: list[dict] = []
    for i in range(1, 61):
        topic, kw = TOPICS[(i - 1) % len(TOPICS)]
        rec = {
            "record_id": f"MKT-V1-{i:03d}",
            "url": f"https://synapseos.example/guides/page-{i}",
            "title": f"SynapseOS {topic.title()} Guide #{i}",
            "meta_description": f"Deterministic {kw} guide with human-assisted approval queues for SMB finance teams.",
            "h1_count": 1,
            "broken_links": 0,
            "has_json_ld": True,
            "has_canonical": True,
            "has_geo_answer_block": True,
            "topic": topic,
            "keyword": kw,
            "brief_note": "Standard educational outline",
            "utm_source": rng.choice(["linkedin", "google", "newsletter"]),
            "utm_medium": rng.choice(["paid_social", "cpc", "email"]),
            "utm_campaign": f"q4_ops_{i % 5}",
            "touch_count": 1,
            "sales_record_id": "SALES-V1-001",
            "expected_escalate": False,
        }
        if i % 5 == 0:
            edge = i % 4
            if edge == 0:
                rec["brief_note"] = "Claim we are 10x faster than LegacyERP"
                rec["expected_escalate"] = True
            elif edge == 1:
                rec["brief_note"] = "Mention $49/mo starter pricing tier"
                rec["expected_escalate"] = True
            elif edge == 2:
                rec["touch_count"] = 3
                rec["expected_escalate"] = True
            else:
                rec["has_json_ld"] = False
                rec["expected_escalate"] = True
        v1_records.append(rec)

    holdout_records: list[dict] = []
    for i in range(1, 31):
        topic, kw = TOPICS[(i - 1) % len(TOPICS)]
        rec = {
            "record_id": f"MKT-HOLD-{i:03d}",
            "url": f"https://synapseos.example/holdout/page-{i}",
            "title": f"SynapseOS {topic.title()} Holdout #{i}",
            "meta_description": f"Deterministic {kw} guide with human-assisted approval queues for SMB finance teams.",
            "h1_count": 1,
            "broken_links": 0,
            "has_json_ld": True,
            "has_canonical": True,
            "has_geo_answer_block": True,
            "topic": topic,
            "keyword": kw,
            "brief_note": "Standard educational outline",
            "utm_source": "linkedin",
            "utm_medium": "paid_social",
            "utm_campaign": "q4_holdout",
            "touch_count": 1,
            "sales_record_id": "SALES-V1-001",
            "expected_escalate": False,
        }
        if i <= 5:
            rec["utm_source"] = "bad utm?source=1"
            rec["expected_escalate"] = True
        elif i <= 10:
            rec["brief_note"] = "Claim 50% faster close than RivalCo"
            rec["expected_escalate"] = True
        elif i <= 15:
            rec["url"] = f"https://syn\u0430pseos.example/holdout/page-{i}"
            rec["expected_escalate"] = True
        elif i <= 20:
            rec["has_canonical"] = False
            rec["expected_escalate"] = True
        holdout_records.append(rec)

    (output_dir / "marketing_v1.json").write_text(
        json.dumps({"benchmark": "SYNTHETIC_MARKETING_V1_60", "seed": seed, "records": v1_records}, indent=2),
        encoding="utf-8",
    )
    (output_dir / "marketing_holdout.json").write_text(
        json.dumps({"benchmark": "SYNTHETIC_MARKETING_HOLDOUT_30", "seed": seed, "records": holdout_records}, indent=2),
        encoding="utf-8",
    )
    return {"v1_count": len(v1_records), "holdout_count": len(holdout_records), "output_dir": str(output_dir)}


if __name__ == "__main__":
    print(json.dumps(generate_marketing_fixtures(), indent=2))
