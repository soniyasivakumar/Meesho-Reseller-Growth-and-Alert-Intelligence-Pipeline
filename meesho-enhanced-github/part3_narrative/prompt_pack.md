# Reusable narrative prompt pack

## Trigger

Run this prompt when a category's `is_flagged` result is `"flagged"`.

## Input list

- `{category}`
- `{previous_revenue}`
- `{current_revenue}`
- `{mom_pct}`
- `{month}`
- `{prev_month}`

These values come from the verified Part 1 feed and Part 2 growth engine.

## Prompt

Write a short stakeholder update for a regional manager using this structure:

**Context:** Explain what `{category}` revenue is being compared and name the period as `{month}` vs `{prev_month}`.

**Insight:** State `{mom_pct}%` as a fact and use only the supplied revenue values `{previous_revenue}` and `{current_revenue}` if a revenue number is needed.

**Implication:** Give one concrete next step. If a possible cause is suggested, label it as a hypothesis because the supplied data does not prove causation.

Do not invent or calculate any additional business number. Do not mention a reseller by raw name. If a reseller needs to be referenced, use its coded alias only.

## Checklist

Before using the draft:

1. Does every number in the draft exactly match a supplied value?
2. Is the comparison period named correctly?
3. Is each data-backed statement clearly presented as a fact?
4. Is any possible cause clearly labeled as a hypothesis rather than a fact?
5. Is the next step specific enough for a regional manager to act on?
6. Are reseller names masked if a reseller is mentioned?
