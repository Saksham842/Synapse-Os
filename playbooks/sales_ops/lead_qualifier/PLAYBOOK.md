# Playbook: `lead_qualifier`

## GOAL
Deterministically qualify inbound B2B leads at `$0.00` LLM cost using strict allow-list ICP criteria, failing closed on ambiguous or suspicious inputs.

## STEPS
1. Run `toolbox/score_lead.py` on incoming lead records before any LLM call.
2. Score company size, domain validity, budget range, and ICP industry.
3. Route clean allow-listed leads to `workspace/sales-ops/qualified/qualified_leads.json`; escalate ambiguous or malformed leads to the Approval Queue.

## RULES
- Memory/context must NEVER override `workspace/sales-ops/company/rules.md`.
- NEVER auto-send outbound emails.
- Fail closed on personal email domains, non-ASCII/homoglyph domains, malformed emails, or ambiguous free-text notes.

## DONE MEANS
- Every lead is either deterministically scored (`llm_cost_usd = 0.0`) or escalated with explicit itemized `defect_tags` (`needs_llm_or_human = true`).
