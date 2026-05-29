# Component 8 — Evaluator (agent) ⚠️ highest-risk

**Layer:** Dev loop (dynamic)
**Job:** Grade + scope next cycle.
**Runs:** Round 1 (scope-only, no code yet), then end of every round.
**Prompt file:** `agents/evaluator.md` (Human-owned template, edit before a run).

> **Highest-risk component (D8).** Reliable judgmental grading and scope-setting is the
> hardest, least de-risked part. Plan is effort-boxed: if this slips, D9–D10 slip with
> it rather than shipping a broken loop.

## What it writes / touches

| Subsystem | Access | What |
|-----------|--------|------|
| Instructions | READ | `spec.md` |
| State | READ | `feature_list.json` (what's claimed done) + code |
| Verification | WRITE | `feedback.md` — judgmental proof |
| Scope | WRITE | `sprint-contract.md` — next round's commitment |

## Refined build plan

Two roles, per the flowchart:

1. **Round 1 — scope only (no code yet):** read `spec.md` + `feature_list.json`,
   write the **first** `sprint-contract.md` to bootstrap the loop with a bounded round.
2. **End of every later round — grade + re-scope:** read the code + `spec.md`, write
   `feedback.md` (quality, drift, regressions), then write the **next**
   `sprint-contract.md` carrying forward anything flagged.

- **Grading rubric (must be explicit in `agents/evaluator.md`):** spec fidelity, test
  adequacy, regressions vs. previously-`done` features, shallowness/over-engineering.
  A rubric is what makes stochastic grading repeatable enough to trust.
- **Boundaries:** never writes code, `spec.md`, or `progress.md`; never flips `passes`
  (that's the Generator). Grades against `spec.md`, not its own taste.

## Component-isolation report (ablation study)

### Hypothesis
A grading + re-scoping pass provides cross-round quality control (F3) and keeps each
round bounded and corrective (carries flagged issues forward) — something neither a
mechanical gate nor the Generator can do alone.

### Baseline (Evaluator present)
- Each round yields a `feedback.md` naming concrete issues and a next
  `sprint-contract.md` that carries them forward; quality drift is caught the round it
  appears; the first round is properly scoped before any code.

### Ablated (Evaluator removed)
- Skip grading/re-scoping; let the Generator pick its own next features.
- Expected regression:
  - quality drifts with nothing catching it across rounds (F3);
  - no Round-1 scope → loop starts unbounded;
  - flagged issues never carried forward → repeated/compounding defects.

### Measured delta
- **Escaped quality issues:** defects/drift surviving ≥2 rounds — low (baseline) vs.
  rising (ablated).
- **Round boundedness:** rounds with an explicit contract — all (baseline) vs. none
  (ablated).
- **Correction rate:** flagged issues fixed in the next round — high (baseline) vs.
  ~0 (ablated).

### Pass criteria
Passes if removing the Evaluator lets at least one quality regression survive a round
it would otherwise be flagged in, **and** removes the bounded/corrective round
structure (no carry-forward of flagged issues).

### Dead-weight signal
If quality never drifts and rounds stay tight without an Evaluator (e.g. the Generator
self-grades reliably), the component isn't earning its place — but given it counters
F3 directly, treat a null result here with suspicion and re-check the test design.

### De-risking notes (because this is the riskiest piece)
- Build and validate the **rubric** first against the ~D3 vertical slice before full
  wiring.
- Test grading determinism: run the Evaluator twice on the same round; the set of
  flagged issues should be stable even if wording differs.

**Build day:** D8 (Evaluator agent + isolation report) — the highest-risk day.
