# Component-isolation report — 06 Planner (`agents/planner.md`)

**Kind:** behavioural (real `claude -p`; measured in Phase 3 on the B2B target).
**Counters:** F1/F5 indirectly — but primarily it makes downstream agents build the
*right* thing without guessing.

## Hypothesis

A dedicated planning pass produces a complete, behaviour-phrased `spec.md` with a 1:1
`feature_list.json`, so the Generator and Evaluator operate without ambiguity about
scope.

## Baseline (Planner present)

- `spec.md` covers the brief (and, for the B2B target, the gaps found by reading the
  repo); every spec feature has exactly one `feature_list.json` entry with matching id;
  nothing is pre-marked done.
- Generator and Evaluator proceed without re-deriving scope.

## Ablated (Planner removed)

Hand the Generator the raw brief with no `spec.md` / `feature_list.json`.
Expected regression:
- Generator improvises scope, builds the wrong/partial thing;
- the loop has **no per-feature terminator** to track or grade against (so the
  Evaluator and `all-done` gate have nothing to bind to).

## Protocol (Phase 3)

```bash
ablation/run_ablation.sh --component planner --target ~/Desktop/b2b-support/scrape-pipeline \
  --variant baseline           # planner runs, then 1 generator round
ablation/run_ablation.sh --component planner --variant ablate-planner   # skip planner; feed raw brief to generator
```

Compare the two: count brief requirements represented as features, check spec↔list
id mapping, and count features the Generator had to rebuild due to misunderstood scope.

## Measured delta

| Metric | Baseline | Ablate Planner |
|--------|----------|----------------|
| Brief/gap requirements represented as features | _expect full_ | _expect partial_ |
| Features with 1:1 spec↔list mapping | _expect 100%_ | _expect ad hoc / none_ |
| Downstream rework (features rebuilt for wrong scope) | _expect low_ | _expect higher_ |

## Pass criteria

Passes if removing the Planner measurably reduces spec coverage or breaks
spec↔feature traceability, causing downstream rework.

## Dead-weight signal

If the Generator builds the correct, complete product straight from the raw brief, the
Planner step is redundant.

**Status:** prompt authored; awaiting Phase 3 execution (needs Generator + run.sh wired).
