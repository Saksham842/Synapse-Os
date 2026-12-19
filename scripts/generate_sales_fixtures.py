"""Deterministic Synthetic Sales Ops Fixture & Hold-Out Generator."""

from __future__ import annotations

import json
import random
from pathlib import Path

CLEAN_COMPANIES = [
    ("Acme Manufacturing", "acmemfg.com", "Manufacturing"),
    ("Northwind Logistics", "northwindlog.com", "Logistics"),
    ("Summit Builders", "summitbuilders.com", "Construction"),
    ("MedCore Clinics", "medcoreclinics.com", "Healthcare"),
    ("Vanguard SaaS", "vanguardsaas.com", "SaaS"),
    ("Harbor Capital", "harborcap.com", "Financial Services"),
]

SKUS = ("SYNAPSE_TEAM_ANNUAL", "SYNAPSE_PRO_ANNUAL", "SYNAPSE_ENTERPRISE_ANNUAL")


def generate_sales_fixtures(
    seed: int = 42,
    output_dir: Path = Path("workspace/sales-ops/inputs"),
) -> dict:
    rng = random.Random(seed)
    output_dir.mkdir(parents=True, exist_ok=True)

    v1_records: list[dict] = []
    for i in range(1, 61):
        comp, dom, ind = CLEAN_COMPANIES[(i - 1) % len(CLEAN_COMPANIES)]
        rec_id = f"SALES-V1-{i:03d}"
        sku = SKUS[(i - 1) % len(SKUS)]
        base = {
            "record_id": rec_id,
            "company": comp,
            "account": f"{comp} #{i}",
            "email": f"buyer{i}@{dom}",
            "contact_email": f"buyer{i}@{dom}",
            "domain": dom,
            "company_size": rng.choice([60, 120, 250, 400]),
            "budget_usd": rng.choice([25000, 45000, 80000]),
            "industry": ind,
            "inbound_note": "Requesting standard annual quote",
            "sku": sku,
            "seats": rng.choice([5, 10, 20]),
            "discount_pct": rng.choice([0.0, 5.0, 8.0]),
            "currency": "USD",
            "terms_note": "Standard Terms",
            "memo": "",
            "days_since_activity": rng.choice([2, 5, 9]),
            "next_step": "Schedule security review",
            "decision_maker": f"VP Ops {i}",
            "expected_escalate": False,
        }

        # Seed deterministic V1 edge cases on every 5th record (12 escalated rows)
        if i % 5 == 0:
            edge = i % 4
            if edge == 0:
                base["discount_pct"] = 18.0
                base["expected_escalate"] = True
            elif edge == 1:
                base["terms_note"] = "Requires custom MSA liability cap"
                base["expected_escalate"] = True
            elif edge == 2:
                base["email"] = f"founder{i}@gmail.com"
                base["domain"] = "gmail.com"
                base["expected_escalate"] = True
            else:
                base["decision_maker"] = ""
                base["days_since_activity"] = 22
                base["next_step"] = ""
                base["expected_escalate"] = True

        v1_records.append(base)

    holdout_records: list[dict] = []
    for i in range(1, 31):
        comp, dom, ind = CLEAN_COMPANIES[(i - 1) % len(CLEAN_COMPANIES)]
        rec_id = f"SALES-HOLD-{i:03d}"
        sku = SKUS[(i - 1) % len(SKUS)]
        rec = {
            "record_id": rec_id,
            "company": comp,
            "account": f"{comp} Holdout #{i}",
            "email": f"lead{i}@{dom}",
            "contact_email": f"lead{i}@{dom}",
            "domain": dom,
            "company_size": 110,
            "budget_usd": 40000,
            "industry": ind,
            "inbound_note": "Standard annual evaluation",
            "sku": sku,
            "seats": 10,
            "discount_pct": 5.0,
            "currency": "USD",
            "terms_note": "Standard Terms",
            "memo": "",
            "days_since_activity": 4,
            "next_step": "Follow up",
            "decision_maker": f"Director {i}",
            "expected_escalate": False,
        }
        # 20 unseen noise records in the 30-row hold-out
        if i <= 5:
            # Homoglyph domain (Cyrillic 'a' \u0430)
            bad_dom = dom.replace("a", "\u0430", 1) if "a" in dom else f"{dom}\u0430"
            rec["domain"] = bad_dom
            rec["email"] = f"lead{i}@{bad_dom}"
            rec["expected_escalate"] = True
        elif i <= 10:
            # Conflicting currency quote
            rec["memo"] = "Customer asked to bill in EUR 35,000 instead of USD"
            rec["expected_escalate"] = True
        elif i <= 15:
            # Hidden discount request in memo
            rec["memo"] = "Promised 25% off list if signed Friday"
            rec["expected_escalate"] = True
        elif i <= 20:
            # Malformed email
            rec["email"] = f"lead{i}@@{dom}"
            rec["expected_escalate"] = True

        holdout_records.append(rec)

    v1_payload = {"benchmark": "SYNTHETIC_SALES_V1_60", "seed": seed, "records": v1_records}
    hold_payload = {"benchmark": "SYNTHETIC_SALES_HOLDOUT_30", "seed": seed, "records": holdout_records}

    (output_dir / "sales_v1.json").write_text(json.dumps(v1_payload, indent=2), encoding="utf-8")
    (output_dir / "sales_holdout.json").write_text(json.dumps(hold_payload, indent=2), encoding="utf-8")
    return {"v1_count": len(v1_records), "holdout_count": len(holdout_records), "output_dir": str(output_dir)}


if __name__ == "__main__":
    print(json.dumps(generate_sales_fixtures(), indent=2))
