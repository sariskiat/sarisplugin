# Component 3 — Verification

**Layer:** 5-tuple (static)
**Purpose:** Mechanical + judgmental proof.
**Counters:** F4 (marks done without testing), F3 (no quality control across rounds), F2 (clean resume).

## Files owned

| File | Owner / writer | Hand-edit? | Role |
|------|----------------|------------|------|
| `init.sh` | Human (template); Generator **runs** it | Yes — before a run, not during | **Mechanical proof.** Deterministic gate: installs deps, runs tests/linters, returns pass/fail. |
| `feedback.md` | Evaluator | No | **Judgmental proof.** The Evaluator's graded read of the round — quality, drift, regressions. |

> Verification has two halves on purpose: a machine half that can't be argued with
> (`init.sh`) and a judgment half that catches what tests can't (`feedback.md`).

## Refined build plan

### `init.sh` — mechanical proof (runs every session)
- Idempotent, deterministic, target-agnostic entry point. Must:
  - set up / verify the environment (deps, venv — invoked here via the project's
    runner, e.g. `uv run`);
  - run the full test suite + linters;
  - exit non-zero on any failure so the Generator **cannot** flip `passes: true`
    without green tests (this is the direct counter to F4).
- Called by the Generator after building each feature, and on every resume to confirm
  the repo is still green before new work (counter to F2 — never build on a broken base).
- **Unit-test best practices** (a doc "included tildi" requirement) are enforced here:
  - tests assert observable behaviour, not implementation structure;
  - one logical assertion per test where practical; deterministic, no network flake;
  - tests are written **before** the feature is marked done (TDD: red → green);
  - never delete or weaken a test to get a pass (mirrors the State hard rule).

### `feedback.md` — judgmental proof (end of round)
- Written by the Evaluator after reading the code + `spec.md`.
- Captures what `init.sh` cannot: spec drift, shallow/regressing implementations,
  missing edge cases, quality concerns — the cross-round quality control that
  defends F3.
- Feeds directly into the next `sprint-contract.md` ([Scope](04-scope.md)).

### Who reads/writes
- **Generator:** READ (runs `init.sh`).
- **Evaluator:** WRITE `feedback.md`; reads `init.sh` results indirectly via State.
- **Planner:** —

## Component-isolation report (ablation study)

### Hypothesis
Mechanical proof (`init.sh`) makes "done" mean "tests pass" not "agent says so" (F4);
judgmental proof (`feedback.md`) catches quality drift tests miss (F3).

### Baseline (Verification present)
- A feature flips to `passes: true` **only** after `init.sh` exits 0.
- Each round produces a `feedback.md` that names concrete quality issues, which shape
  the next contract.
- Regressions are caught the round they appear.

### Ablated (Verification removed)
- **`init.sh` ablation:** disable the gate (let the Generator self-declare done).
  Expected: features marked `done` while tests are red or absent — the **F4 signature**.
- **`feedback.md` ablation:** skip Evaluator grading. Expected: quality drifts across
  rounds with nothing catching it; shallow implementations accumulate (F3 signature).

### Measured delta
- **False "done":** features marked done but failing `init.sh` when re-checked —
  0 (baseline) vs. >0 (ablated, `init.sh` removed).
- **Escaped quality issues:** defects/drift surviving ≥2 rounds —
  ~0 (baseline) vs. rising (ablated, `feedback.md` removed).

### Pass criteria
Passes if removing `init.sh` produces at least one feature marked done with red/absent
tests, **and** removing `feedback.md` lets at least one quality regression survive a
round it would otherwise have been flagged in.

### Dead-weight signal
If "done" features are always genuinely green even without `init.sh`, or quality never
drifts without `feedback.md`, that half of Verification isn't earning its place.

**Build day:** D3 (Setup + verification + isolation reports). `feedback.md` quality is
tied to the Evaluator — the highest-risk component (D8).
