# Sales Ops Policy & Human-Interrupt Rules (`workspace/sales-ops/company/rules.md`)

- **Autonomy Ceiling:** `human-assisted` only. **NEVER auto-send** outbound emails or proposals.
- **Hard Human-Interrupt Triggers (Mandatory Escalation to Approval Queue):**
  1. **Discount > 10%:** Any quote or memo requesting a discount above `10%`.
  2. **Custom Legal / MSA Terms:** Any non-standard legal clause, redline, indemnity, or custom MSA request.
  3. **Missing Decision-Maker Contact:** Any active deal or quote missing a named decision-maker contact.
  4. **Duplicate CRM Account / Contact:** Any exact or normalized duplicate CRM account or contact.
- **Confidence & Fail-Closed Gate:** Drop findings below `80%` confidence; escalate ambiguous free-text inbound notes, personal-domain leads, homoglyph/non-ASCII domains, conflicting currencies, or malformed emails.
