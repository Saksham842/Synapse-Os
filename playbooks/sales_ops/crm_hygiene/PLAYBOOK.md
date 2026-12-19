# Playbook: `crm_hygiene`

## GOAL
Detect stale deals, missing next steps, missing decision-makers, and duplicate CRM accounts/contacts deterministically at `$0.00` LLM cost.

## STEPS
1. Run `toolbox/detect_crm_issues.py` across active CRM records.
2. Flag deals stale `> 14` days, missing `next_step`, missing `decision_maker`, and normalized duplicate accounts/contacts.
3. Emit findings `>= 80%` confidence to `workspace/sales-ops/crm_flags/crm_issues.json` and escalate `HIGH`/`CRITICAL` flags to the Approval Queue.

## RULES
- Drop findings below `80%` confidence.
- Escalate duplicate CRM accounts and missing decision-maker contacts per `rules.md`.

## DONE MEANS
- All CRM hygiene flags carry explicit `confidence >= 0.80` and itemized `defect_tags`.
