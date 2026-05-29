# Component 4 — Scope

**Layer:** 5-tuple (static)
**Purpose:** This cycle's commitment.
**Counters:** F3 (drift/regression), F4 (claiming done without proof) — by bounding what a round may touch.

## Files owned

| File | Owner / writer | Hand-edit? | Role |
|------|----------------|------------|------|
| `sprint-contract.md` | Evaluator | No | The explicit, bounded commitment for the upcoming round: which features the Generator may work on, and the bar they must clear. |

## Refined build plan

### `sprint-contract.md` — this round's commitment
- Written by the Evaluator. **Two distinct moments:**
  1. **Round 1 (scope-only, no code yet):** per the flowchart, the Evaluator runs
     *before any code exists* to produce the first contract from `spec.md` +
     `feature_list.json`. This bootstraps the loop with a bounded first round.
  2. **End of every later round:** the Evaluator writes the *next* contract (Round
     N+1) informed by `feedback.md`.
- The Generator **READs** the contract and treats it as a fence: it builds only what
  the contract names, in the order it names — this is the scope control that stops the
  agent sprawling across the whole spec at once and prevents half-finished horizontal
  work (counter to F3).
- Suggested contents:
  - **In scope:** explicit feature IDs from `feature_list.json` for this round.
  - **Out of scope / deferred:** named, so the Generator doesn't wander.
  - **Done bar:** what "done" means this round (tests green via `init.sh`, no
    regressions in previously-`done` features).
  - **Carry-over:** anything `feedback.md` flagged that must be fixed before new work.

### Who reads/writes
- **Evaluator:** WRITE `sprint-contract.md`.
- **Generator:** READ `sprint-contract.md`.
- **Planner:** —

## Component-isolation report (ablation study)

### Hypothesis
A bounded per-round contract keeps the Generator working a **vertical slice** (a few
features fully finished) instead of sprawling horizontally and leaving everything
half-done — and forces unfinished/regressed work to be carried over, not abandoned.

### Baseline (Scope present)
- Each round, the Generator touches only contracted feature IDs and finishes them to
  the done bar before the round ends.
- Carry-over items from `feedback.md` are addressed first in the next round.
- Round-over-round, the count of fully-`done` features rises steadily.

### Ablated (Scope removed)
- Remove `sprint-contract.md` (or let the Generator read the whole `spec.md` as its
  scope each round).
- Expected regression:
  - Generator spreads across many features → many **in_progress, few done**
    (horizontal sprawl, the F3 signature).
  - Flagged issues from `feedback.md` get dropped because nothing carries them forward.

### Measured delta
- **Completion shape:** ratio of `done` to `in_progress` features per round — high
  (baseline) vs. low (ablated).
- **Carry-over honoured:** flagged issues fixed next round — yes (baseline) vs.
  dropped (ablated).
- **Scope adherence:** features touched outside the intended slice — 0 (baseline) vs.
  >0 (ablated).

### Pass criteria
Passes if removing the contract measurably lowers the done/in_progress ratio **or**
causes at least one `feedback.md` item to be dropped that the contract would have
carried over.

### Dead-weight signal
If the Generator naturally works tight vertical slices and never drops feedback even
without a contract, Scope is redundant — fold its done-bar into `CLAUDE.md` and cut.

**Build day:** D6 region (Scope sits with Evaluator concerns); first contract is
exercised by the Round-1 scope-only step and the ~D3 vertical-slice smoke test.
