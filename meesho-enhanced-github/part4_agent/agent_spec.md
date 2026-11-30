# Agent specification

## Goal

Keep Meesho category managers informed of categories whose month-on-month revenue moves beyond the 8% threshold, with a human approving every drafted message before it goes out.

## Tools

The agent uses:

- `validate_feed()` from Part 2
- `mom_growth()` from Part 2
- `is_flagged()` from Part 2
- the deterministic prompt-pack template-fill function in the mock runner

## Memory / State

Between runs, the useful state is the previous month's verified revenue by category. The runner receives that previous feed explicitly so the calculation is reproducible rather than relying on hidden state.

## Planner

1. Load the monthly revenue feed and run `validate_feed`.
2. If the feed is invalid, Hard Stop and report the validation errors.
3. If valid, compute `mom_growth` for every category against the previous month.
4. Run `is_flagged` on every category.
5. Sort flagged categories by absolute MoM percentage, descending.
6. Draft a message for at most the top 3 flagged categories.
7. Log remaining flagged categories as `suppressed, review manually` without drafting a message.
8. Log exact-boundary categories in `escalated_categories` without drafting a message.
9. Emit one structured JSON object for the run.

## Feedback loop

No message is sent automatically. Drafts are marked as held for human approval. The runner does not connect to Gmail, SMTP, or any other sending service.

## Guardrails

### Input guardrail

`validate_feed` must pass before any MoM calculation or drafting happens.

### Action guardrail

The agent only drafts and holds messages. It never auto-sends a message.

### Output guardrail

Every number in a drafted message must trace back to a Part 1 value or a Part 2 calculated value. No extra business figures are invented.

## Stopping conditions

### Success

The run produces the expected drafts, or correctly produces zero drafts when nothing crosses the threshold, and every number in each draft is traceable.

### Error

If `validate_feed` returns `False`, the run is a Hard Stop. Validation errors are surfaced and no MoM computation is attempted.

## Given-When-Then agent specifications

### 1. April to May Ethnic Wear

**Given** April to May Ethnic Wear revenue moves from 104520.77 to 185107.61,  
**When** the agent evaluates the category,  
**Then** `mom_growth` returns 77.1 and `is_flagged` returns `"flagged"`.

### 2. May to June Beauty & Personal Care

**Given** May to June Beauty & Personal Care revenue moves from 35542.11 to 37559.07,  
**When** the agent evaluates the category,  
**Then** `mom_growth` returns 5.67 and `is_flagged` returns `"not_flagged"`.

### 3. Exact threshold boundary

**Given** previous revenue is 100000 and current revenue is 108000,  
**When** the agent evaluates the category,  
**Then** `mom_growth` returns exactly 8.0 and `is_flagged` returns `"escalate_exact_boundary"`.

### 4. Corrupted feed

**Given** the current feed contains the supplied corrupted rows,  
**When** the agent validates the feed,  
**Then** validation fails with exactly the three specified errors and the run stops before MoM computation.
