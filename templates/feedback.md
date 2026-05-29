<!--
  TEMPLATE for COMPONENT 3 (Verification) — feedback.md: the JUDGMENTAL proof.
  Written by the Evaluator at the END of each round, after reading the code + spec.md.
  Captures what init.sh CANNOT: spec drift, shallow/regressing implementations, missing
  edge cases (counters F3). Feeds directly into the next sprint-contract.md.
  Read-only for everyone else. The Evaluator OVERWRITES this each round (latest grade);
  the durable history lives in git + progress.md.
-->
# feedback.md — round <N> grade

**Round:** <N>   **Date:** <YYYY-MM-DD>   **Commit graded:** <hash>
**init.sh at grade time:** <green | red>

## Rubric scores (grade against spec.md, not taste)

| Dimension | Verdict | Notes |
|-----------|---------|-------|
| **Spec fidelity** — does it do what spec.md says? | ok / drift / missing | |
| **Test adequacy** — tests assert behaviour, cover edges, not deletable? | ok / weak | |
| **Regressions** — any previously-`done` feature now broken? | none / <ids> | |
| **Shallowness / over-engineering** — right depth for the feature? | ok / shallow / over | |

## Concrete issues (each becomes a carry-over or a fix)

- [ ] **<ISSUE-1>** (feature <F-NNN>): <what's wrong, observable> → <required fix>
- [ ] **<ISSUE-2>** …

## Features verified this round

- <F-NNN>: <confirmed behaviour matches spec, or why not>

## Carry-forward into next sprint-contract.md

- <issues above that must be fixed before new work>
