"""Manifest health check verifying PLAYBOOK.md, toolbox/, and manifest.json integrity."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REQUIRED_SECTIONS = ("## GOAL", "## STEPS", "## RULES", "## DONE MEANS")
EXPECTED_PLAYBOOKS: dict[str, tuple[str, ...]] = {
    "back_office": ("receipt_scanner", "expense_reconciler", "bank_reconciliation"),
    "sales_ops": ("lead_qualifier", "proposal_drafter", "crm_hygiene"),
    "marketing_ops": ("seo_geo_auditor", "content_brief_builder", "campaign_attribution"),
}


def check_playbooks(playbooks_root: Path = Path("playbooks")) -> dict:
    results: dict[str, dict] = {}
    all_ok = True

    dept_map = (
        {"": EXPECTED_PLAYBOOKS["back_office"]}
        if playbooks_root.name == "back_office"
        else EXPECTED_PLAYBOOKS
    )

    for dept, names in dept_map.items():
        for name in names:
            pkg_dir = (playbooks_root / dept / name) if dept else (playbooks_root / name)
            errors: list[str] = []
            manifest_path = pkg_dir / "manifest.json"
            playbook_path = pkg_dir / "PLAYBOOK.md"

            if not manifest_path.exists():
                errors.append("missing manifest.json")
            else:
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                if manifest.get("autonomy_level") != "human-assisted":
                    errors.append("autonomy_level must be human-assisted")
                for tool_rel in manifest.get("toolbox", []):
                    if not (pkg_dir / tool_rel).exists():
                        errors.append(f"missing toolbox script: {tool_rel}")

            if not playbook_path.exists():
                errors.append("missing PLAYBOOK.md")
            else:
                text = playbook_path.read_text(encoding="utf-8")
                for sec in REQUIRED_SECTIONS:
                    if sec not in text:
                        errors.append(f"PLAYBOOK.md missing section {sec}")

            ok = len(errors) == 0
            all_ok = all_ok and ok
            results[name] = {"ok": ok, "errors": errors}

    return {"ok": all_ok, "playbooks": results}


if __name__ == "__main__":
    report = check_playbooks()
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["ok"] else 1)
