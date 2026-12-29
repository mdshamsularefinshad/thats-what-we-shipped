# Spec: <feature name>

Date: YYYY-MM-DD
Risk: normal | high-risk (why)
Plan: ../plans/YYYY-MM-DD-<slug>.md
Inputs: research brief ../research/<file> (if any) · design brief ../design/<file> (if any)

## Goal
One or two sentences. What the user gets, in their words.

## Chosen approach
How it works in a few plain lines, and why it beat the others.
Rejected: <option> — one line why. <option> — one line why.

## Behaviour
Normal flow, then errors and edge behaviour, as the user would see it.

## Edge-case matrix
| # | Scenario or risk | Expected behaviour | Mitigation / design decision | Test or verification | Status |
|---|---|---|---|---|---|
| 1 | | | | | open |

Test or verification starts with one of: `test` (which one) · `by hand` (who looks at what) · `not tested` (why: rare, and little harm). A row that could leak data, charge wrongly, lose data or let someone in is always `test`. Full rule: top of the edge-case checklist.
Status values: open · handled (code in place) · verified (test or check passed, named) · accepted-risk (user decided) · out-of-scope.
Excluded risk groups and why: …

## Acceptance criteria
1. … (each one testable)

## Touches
Files, tables, endpoints, migrations, config, third parties.

## Out of scope

## Open questions
| # | Decision | Recommended | Answer (user's words) | Date |
|---|---|---|---|---|
| 1 | | | | |

Resolved ones stay here with the answer and date.

## Assumptions
Decisions the user left open: what was assumed, and what changes if it is wrong. Listed at Gate 1.
- …

## Done when
All acceptance criteria verified, matrix rows handled or verified or explicitly accepted, review findings resolved or accepted.
