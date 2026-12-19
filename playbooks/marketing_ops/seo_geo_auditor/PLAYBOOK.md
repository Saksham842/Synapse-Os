# Playbook: `seo_geo_auditor`

## GOAL
Deterministically audit landing pages and articles for technical SEO and GEO citation readiness at `$0.00` LLM cost.

## STEPS
1. Run `toolbox/audit_page.py` on incoming page records before any LLM call.
2. Check ASCII URL/domain, canonical tag, title/meta length, single H1 hierarchy, zero broken links, JSON-LD schema, and GEO answer block.
3. Write clean audits to `workspace/marketing-ops/audits/seo_geo_audits.json`; escalate technical or semantic gaps to the Approval Queue.

## RULES
- NEVER auto-publish landing page edits.
- Fail closed on non-ASCII spoofed domains, missing canonical tags, or missing JSON-LD.

## DONE MEANS
- Every page is deterministically audited (`llm_cost_usd = 0.0`) or escalated with explicit `defect_tags`.
