# Playbook: `content_brief_builder`

## GOAL
Build deterministic content outlines from allow-listed topics and keywords at `$0.00` LLM cost, escalating narrative drafting or risky claims to human approval.

## STEPS
1. Run `toolbox/build_outline.py` before any LLM call.
2. Verify topic/keyword allow-list membership and absence of unverified competitor claims, pricing mentions, or brand-voice deviations.
3. Write outlines to `workspace/marketing-ops/briefs/content_briefs.json`; escalate flagged briefs to the Approval Queue.

## RULES
- NEVER auto-publish posts (`auto_publish = false`).
- Escalate any unverified competitor claim, unapproved pricing mention, or brand-voice deviation per `rules.md`.

## DONE MEANS
- Zero auto-published drafts; every brief has deterministic outline structure or itemized `defect_tags`.
