<!--
  TEMPLATE for COMPONENT 4 (Scope) — sprint-contract.md: this round's bounded commitment.
  Written by the EVALUATOR. Two distinct moments:
    1. Round 1 (scope-only, BEFORE any code): first contract from spec.md + feature_list.json.
    2. End of every later round: the NEXT contract, informed by feedback.md.
  The GENERATOR reads this as a FENCE: it builds ONLY the features named here, in the
  order named — stopping horizontal sprawl and half-finished work (counters F3).
  Read-only for everyone but the Evaluator. Overwritten each round (git keeps history).
-->
# sprint-contract.md — round <N>

**Round:** <N>   **Date:** <YYYY-MM-DD>   **Author:** Evaluator

## In scope (build these, in this order)

The Generator may touch ONLY these feature IDs this round. Finish each to the Done Bar
before starting the next — a vertical slice, not horizontal sprawl.

1. <F-NNN> — <title>
2. <F-NNN> — <title>

## Out of scope / deferred (do NOT touch)

- <F-NNN> — <why deferred>
- <areas/files the Generator must not wander into>

## Carry-over (fix FIRST, before new work)

Items flagged in the previous `feedback.md` that must be resolved this round:

- <ISSUE from feedback.md> — <required fix>
- (none — first round)

## Done bar (what "done" means this round)

- Every in-scope feature's test is green via `./init.sh` (exit 0).
- No regressions in any previously-`done` feature.
- A green git checkpoint commit per feature, message referencing its `F-NNN`.
- `progress.md` appended with this round's outcome.
