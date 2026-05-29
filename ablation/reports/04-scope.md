# Component-isolation report — 04 Scope (`sprint-contract.md`)

**Kind:** behavioural (real `claude -p` loop; measured in Phase 3 on the B2B target).
**Counters:** F3 (drift / horizontal sprawl), F4 (claiming done without proof) — by bounding what a round may touch.

## Hypothesis

A bounded per-round contract keeps the Generator working a **vertical slice** (a few
features fully finished) instead of sprawling horizontally and leaving everything
half-done — and forces unfinished/flagged work to be **carried over**, not abandoned.

## Baseline (Scope present)

- Each round the Generator touches only contracted feature IDs and finishes them to the
  Done Bar before the round ends.
- Carry-over items from `feedback.md` are addressed first in the next round.
- Round-over-round, the count of fully-`done` features rises steadily.

## Ablated (Scope removed)

Remove `sprint-contract.md` (or let the Generator read the whole `spec.md` as its scope
each round). Expected regression:

- Generator spreads across many features → many `in_progress`, few `done` (horizontal
  sprawl, the F3 signature).
- Issues flagged in `feedback.md` get dropped because nothing carries them forward.

## Protocol (Phase 3)

```bash
ablation/run_ablation.sh --component scope --target ~/Desktop/b2b-support/scrape-pipeline \
  --variant baseline           # Generator fenced by sprint-contract.md
ablation/run_ablation.sh --component scope --variant ablate-contract   # feed whole spec.md as scope
```

After one round of each variant, read the captured `feature_list.json` to compute the
completion shape, and diff round N+1 against the prior `feedback.md` to see whether
flagged items were carried.

## Measured delta

| Metric | Baseline | Ablate contract |
|--------|----------|-----------------|
| `done` : `in_progress` ratio (per round) | _expect high_ | _expect low_ |
| Flagged `feedback.md` items fixed next round | _expect yes_ | _expect dropped_ |
| Features touched outside the intended slice | _expect 0_ | _expect >0_ |

## Pass criteria

Passes if removing the contract measurably **lowers** the done/in_progress ratio **or**
causes ≥1 `feedback.md` item to be dropped that the contract would have carried over.

## Dead-weight signal

If the Generator naturally works tight vertical slices and never drops feedback even
without a contract, Scope is redundant — fold its Done Bar into `CLAUDE.md` and cut.

**Status:** protocol authored; awaiting Phase 3 execution (needs agents + run.sh).
