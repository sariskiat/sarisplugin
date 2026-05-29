# Ablation studies — methodology

Every component ships a **component-isolation report** (`ablation/reports/NN-<component>.md`).
An ablation is the evidence a piece of scaffolding earns its place: run the loop
with the component's rule **present**, then again with it **removed**, on the
**same input**, and confirm the agent's behaviour changes in exactly the way the
rule was designed to produce. *If removing a rule changes nothing, it is dead
weight and gets cut.*

## Shared report shape (from plan/00-overview.md)

1. **Hypothesis** — the behaviour the rule should cause.
2. **Baseline (rule present)** — expected/observed.
3. **Ablated (rule removed)** — what to delete/disable + expected regression.
4. **Measured delta** — the concrete observable difference proving causation.
5. **Pass criteria** — report passes only if the delta appears.
6. **Dead-weight signal** — what a null result looks like.

## Two kinds of ablation in this build

| Kind | Components | How it's measured | When it runs |
|------|-----------|-------------------|--------------|
| **Mechanical** | State lib, init.sh gate, bootstrap idempotency, run.sh sequencing, git checkpoints | Deterministic, no LLM — executable pytest / shell harness. Cheap, in CI. | At component build time. |
| **Behavioural** | Instructions (token balloon), Planner coverage, Generator discipline, Evaluator QC | Real `claude -p` loop runs, baseline vs ablated, diffed on captured outputs. Costs money. | Batched in Phase 3 against the B2B target. |

Both kinds use the same report shape; behavioural reports include the exact
runnable command and the captured metric tables.

## Instrumentation

`claude -p --output-format json` returns a `usage` block per run:

```json
{"result": "...", "usage": {"input_tokens": N, "output_tokens": N,
 "cache_read_input_tokens": N, "cache_creation_input_tokens": N},
 "total_cost_usd": 0.xx}
```

- **Orientation tokens** (F5 signature) = `input_tokens` of the agent's *first*
  turn before its first productive edit. A spike when `CLAUDE.md`/State is removed
  is the measured delta.
- **Convention violations / false-done / regressions** are counted by inspecting
  the captured `feature_list.json`, `progress.md`, git log, and `init.sh` exit
  codes after each variant run.

`scripts/timeout.sh` bounds every agent invocation so a hung run can't stall the
study.

## Layout

```
ablation/
  README.md            # this file
  run_ablation.sh      # driver: runs one variant in a throwaway clone, captures outputs
  reports/NN-*.md      # the 8 component-isolation reports (the deliverable)
  results/             # gitignored: captured run artifacts per variant
  sandbox/             # gitignored: throwaway clones of the target
```
