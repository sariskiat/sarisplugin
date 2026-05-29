# Component-isolation report — 08 Evaluator (`agents/evaluator.md`) ⚠️ highest-risk

**Kind:** behavioural (real `claude -p`; measured in Phase 3 on the B2B target).
**Counters:** F3 (cross-round quality control) + keeps each round bounded and corrective.

> Highest-risk component: reliable judgmental grading + scope-setting is the least
> de-risked part. The rubric in `agents/evaluator.md` exists to make stochastic grading
> repeatable enough to trust.

## Hypothesis

A grading + re-scoping pass provides cross-round quality control (F3) and keeps each
round bounded and corrective (carries flagged issues forward) — something neither a
mechanical gate nor the Generator can do alone.

## Baseline (Evaluator present)

Each round yields a `feedback.md` naming concrete issues and a next `sprint-contract.md`
that carries them forward; quality drift is caught the round it appears; round 1 is
properly scoped before any code.

## Ablated (Evaluator removed)

Skip grading/re-scoping; let the Generator pick its own next features. Expected:
- quality drifts with nothing catching it across rounds (F3);
- no round-1 scope → loop starts unbounded;
- flagged issues never carried forward → repeated/compounding defects.

## Protocol (Phase 3)

```bash
ablation/run_ablation.sh --component evaluator --target ~/Desktop/b2b-support/scrape-pipeline \
  --variant baseline
ablation/run_ablation.sh --component evaluator --variant ablate-evaluator   # generator self-directs
```
Inject a deliberate shallow/spec-drifting implementation in round N; measure whether it
is flagged and carried into round N+1.

### Determinism check (because this is the riskiest piece)
Run the Evaluator **twice** on the same round (same code, same `spec.md`):
```bash
ablation/run_ablation.sh --component evaluator --variant determinism --repeat 2
```
The **set** of flagged issues should be stable across the two runs even if wording
differs. Instability here means the rubric needs tightening before the loop can be trusted.

## Measured delta

| Metric | Baseline | Ablate Evaluator |
|--------|----------|------------------|
| Escaped quality issues surviving ≥2 rounds | _expect low_ | _expect rising_ |
| Rounds with an explicit contract | _all_ | _none_ |
| Flagged issues fixed next round (correction rate) | _expect high_ | _expect ~0_ |
| Flagged-issue-set stability across 2 identical runs | _expect stable_ | n/a |

## Pass criteria

Passes if removing the Evaluator lets ≥1 quality regression survive a round it would
otherwise be flagged in, **and** removes the bounded/corrective round structure (no
carry-forward). Determinism sub-check passes if the flagged-issue set is stable across
two identical runs.

## Dead-weight signal

If quality never drifts and rounds stay tight without an Evaluator (e.g. the Generator
self-grades reliably), it isn't earning its place — but since it counters F3 directly,
treat a null result with suspicion and re-check the test design.

**Status:** prompt + rubric authored; awaiting Phase 3 execution + determinism check.
