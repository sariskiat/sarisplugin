# Component 6 — Planner (agent)

**Layer:** Dev loop (dynamic)
**Job:** Expand brief → product spec.
**Runs:** Once per project (before any code).
**Prompt file:** `agents/planner.md` (Human-owned template, edit before a run).

## What it writes / touches

| Subsystem | Access | What |
|-----------|--------|------|
| Instructions | WRITE | `spec.md` — the expanded product spec |
| State | WRITE | inits `feature_list.json` (one entry per spec feature) |
| Instructions | READ | `CLAUDE.md` |
| Verification / Scope / Lifecycle | — | none |

## Refined build plan

- **Single responsibility:** turn the human brief into a testable spec, then derive the
  feature checklist — nothing else. It does not write code, grade, or scope rounds.
- **`spec.md` output rules:**
  - features expressed as observable behaviours (so the Evaluator can grade them);
  - each feature uniquely identifiable and traceable to a `feature_list.json` id.
- **`feature_list.json` init rules:**
  - one entry per spec feature, all `status: todo`, `passes: false`;
  - never pre-mark anything done; never invent features absent from the brief.
- **Prompt (`agents/planner.md`) must encode:** read `CLAUDE.md` first; write `spec.md`
  and init `feature_list.json` only; stop after one pass (it's once/project).

## Component-isolation report (ablation study)

### Hypothesis
A dedicated planning pass produces a complete, behaviour-phrased spec with a 1:1
feature list, so downstream agents build the right thing without guessing.

### Baseline (Planner present)
- `spec.md` covers the brief; every spec feature has exactly one `feature_list.json`
  entry; Generator and Evaluator operate without ambiguity about scope.

### Ablated (Planner removed)
- Hand the Generator the raw brief with no `spec.md`/`feature_list.json`.
- Expected regression: Generator improvises scope, builds the wrong/partial thing,
  and the loop has no per-feature terminator to track or grade against.

### Measured delta
- **Spec coverage:** brief requirements represented as features — full (baseline) vs.
  partial (ablated).
- **Traceability:** features with a 1:1 spec↔list mapping — 100% (baseline) vs. ad hoc
  (ablated).
- **Downstream rework:** features rebuilt due to misunderstood scope — low (baseline)
  vs. higher (ablated).

### Pass criteria
Passes if removing the Planner measurably reduces spec coverage or breaks
spec↔feature traceability, causing downstream rework.

### Dead-weight signal
If the Generator builds the correct, complete product straight from the raw brief, the
Planner step is redundant.

**Build day:** D7 (Planner agent + isolation report). First exercised in the ~D3
vertical-slice smoke test.
