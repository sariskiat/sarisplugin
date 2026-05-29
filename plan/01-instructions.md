# Component 1 — Instructions

**Layer:** 5-tuple (static)
**Purpose:** How to behave + what to build.
**Counters:** F5 (token balloon from re-discovery), F1 (context lost between sessions).

## Files owned

| File | Owner / writer | Hand-edit? | Role |
|------|----------------|------------|------|
| `CLAUDE.md` | Human | **Yes** — this is your config | The standing rules every agent reads on every run. |
| `spec.md` | Planner (written), all read | No | The expanded product spec — *what* to build, derived from the brief. |

> Note: `spec.md` is physically authored by the Planner ([06](06-agent-planner.md)),
> but it lives in the Instructions subsystem because, once written, it functions as a
> read-only instruction every agent obeys.

## Refined build plan

### `CLAUDE.md` — standing rules
- **Single source of behavioural truth.** Loaded into context at the start of every
  session so the agent never re-derives conventions by scanning the repo (kills F5).
- Must contain, at minimum:
  - **Roles & boundaries** — which agent may write which files (mirror the ownership
    matrix in [00-overview](00-overview.md)).
  - **Hard rules** — never hand-edit agent-owned state; never delete/rewrite passing
    tests; never push to protected branches; always run `init.sh` before claiming a
    feature done.
  - **Stack invariants** — language/runtime, how to run tests, how to run the app.
  - **Loop protocol** — the file handoff order Planner → Generator → Evaluator.
  - **Git + unit-test best practices** (the doc's two explicit "included tildi"
    requirements) — kept here as the behavioural contract; mechanics live in
    [Lifecycle](05-lifecycle.md) and [Verification](03-verification.md).
- **Keep it terse and stable.** It is config, not a scratchpad. Churn here = churn in
  every agent's behaviour.

### `spec.md` — the product spec
- Written once by the Planner from the human brief; expanded into testable feature
  statements. Read-only for Generator and Evaluator.
- Each feature in `spec.md` must map 1:1 to an entry in `feature_list.json`
  ([State](02-state.md)) so "what to build" and "what's true" never diverge.
- Behaviours, not structures: phrase features as observable outcomes so the
  Evaluator can grade them.

### Who reads/writes
- **Planner:** WRITE `spec.md`. READ `CLAUDE.md`.
- **Generator:** READ both.
- **Evaluator:** READ both.

## Component-isolation report (ablation study)

### Hypothesis
A standing `CLAUDE.md` lets the agent act correctly **without re-scanning the repo**,
cutting token use and preventing convention drift across sessions.

### Baseline (rule present)
- Session 2+ starts by reading `CLAUDE.md` + `spec.md` and proceeds straight to work.
- Token count for "orientation" (everything before the first productive edit) is low
  and roughly constant across sessions.
- Conventions (test command, branch rules, file ownership) are honoured identically
  run to run.

### Ablated (rule removed)
- Delete `CLAUDE.md` (or strip it to an empty stub) and start a fresh session against
  the same repo state.
- Expected regression:
  - Agent re-discovers the project (globbing, reading many files) before acting →
    **orientation token count spikes** (the F5 signature).
  - Convention violations appear: wrong test command, edits to files it shouldn't own,
    or a commit to a protected branch.
  - `spec.md` ablation variant: blank the spec and confirm the Generator builds the
    wrong thing or stalls asking what to build — proving the spec, not guesswork,
    drives the work.

### Measured delta
- **Tokens:** orientation tokens (baseline) vs. (ablated). Expect a clear increase
  when removed.
- **Compliance:** count of rule violations per session: ~0 (baseline) vs. ≥1 (ablated).

### Pass criteria
Report passes if removing `CLAUDE.md` measurably increases orientation tokens **and**
produces at least one convention violation that the present rule prevented.

### Dead-weight signal
If the agent behaves identically and uses the same tokens with `CLAUDE.md` gone, the
file is redundant with other context and should be trimmed or cut.

**Build day:** D1 (Instructions), with spec.md exercised during the Planner work (D7) and the ~D3 vertical-slice smoke test.
