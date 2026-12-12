"""Manifest health check verifying PLAYBOOK.md, toolbox/, and manifest.json integrity."""

from __future__ import annotations

import json
import sys
from pathlib import Path

REQUIRED_SECTIONS = ("## GOAL", "## STEPS", "## RULES", "## DONE MEANS")
EXPECTED_PLAYBOOKS = ("receipt_scanner", "expense_reconciler", "bank_reconciliation")


def check_playbooks(base_dir: Path = Path("playbooks/back_office")) -> dict:
    results: dict[str, dict] = {}
    all_ok = True

    for name in EXPECTED_PLAYBOOKS:
        pkg_dir = base_dir / name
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
