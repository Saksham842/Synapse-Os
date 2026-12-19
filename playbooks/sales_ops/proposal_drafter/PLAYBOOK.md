# Playbook: `proposal_drafter`

## GOAL
Assemble deterministic pricing quotes from standard SKU tables at `$0.00` LLM cost, enforcing the `10%` discount cap and escalating custom scopes to human approval.

## STEPS
1. Run `toolbox/assemble_quote.py` before any LLM call.
2. Verify SKU, seat count, single USD ledger currency, discount `<= 10%`, and standard terms.
3. Write draft quotes to `workspace/sales-ops/proposals/draft_proposals.json`; escalate any rule breach to the Approval Queue.

## RULES
- NEVER auto-send proposals or outbound emails (`auto_send = false`).
- Escalate any discount `> 10%`, hidden discount memo, custom legal/MSA terms, or conflicting currency quote.

## DONE MEANS
- Zero auto-sent proposals; every quote has deterministic line-item math or itemized `defect_tags` in the Approval Queue.
