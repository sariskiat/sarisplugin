# Component 5 — Lifecycle

**Layer:** 5-tuple (static)
**Purpose:** Setup + orchestration + checkpoints.
**Counters:** F1/F2 (durable resume via git checkpoints), and operationally enables every other component to run.

## Files owned

| File | Owner / writer | Hand-edit? | Role |
|------|----------------|------------|------|
| `bootstrap.sh` | Human (template) | Yes — before a run | **One-time setup.** Scaffolds the **empty** state files and repo skeleton. |
| `run.sh` | Human (template) | Yes — before a run | **Orchestration.** Drives the whole Planner → Generator → Evaluator loop from one command. |
| git history | Generator (via agent) | Via the agent, not by hand | **Checkpoints.** Every round's commit = a restorable, auditable savepoint. |

## Refined build plan

### `bootstrap.sh` — one-time setup
- Run once per project. Per the flowchart, it scaffolds **EMPTY** files —
  `CLAUDE.md`, `feature_list.json`, `progress.md` — plus the repo skeleton and
  `git init`. It does **not** populate them; the agents do.
- Idempotent: safe to re-run without clobbering existing agent-owned state.

### `run.sh` — orchestration (the single command)
- The one command the user invokes. Encodes the exact run sequence from the flowchart:
  1. `bootstrap.sh` (if not already set up)
  2. **Planner** — once/project: writes `spec.md`, populates `feature_list.json`
  3. **Evaluator — Round 1 (scope only, no code yet):** writes first `sprint-contract.md`
  4. **ROUND LOOP** until `feature_list.json` is all `passes: true`:
     - **Generator** (per feature): build → run `init.sh` → git commit → flip passes → append `progress.md`
     - **Evaluator** (end of round): write `feedback.md` + next `sprint-contract.md`
  5. Loop gate: `feature_list.json` all done? **no →** next round; **yes →** PROJECT END
- Agents never talk directly; `run.sh` only shuttles control — **files are the only bridge.**

### git history — checkpoints
- The Generator commits after each feature/round, producing restorable savepoints that
  make resume safe (defends F1/F2: a broken round can be reset to the last green commit).
- **Git best practices** (a doc "included tildi" requirement) enforced via `CLAUDE.md`
  + this component:
  - one logical change per commit; descriptive messages tied to feature IDs;
  - never force-push; never push to protected branches (`main`/`develop`) — work on a
    branch and checkpoint there;
  - commit only when work is green (after `init.sh` passes), so every checkpoint is a
    known-good state.

### Who reads/writes
- **Generator:** WRITE git commits; runs within the loop `run.sh` drives.
- **Planner / Evaluator:** invoked by `run.sh`; don't own Lifecycle files.

## Component-isolation report (ablation study)

### Hypothesis
Orchestration + git checkpoints make the loop **runnable from one command** and
**safely resumable**: a bad round can be rolled back to the last green commit instead
of corrupting the project.

### Baseline (Lifecycle present)
- `run.sh` drives the full sequence end-to-end in a single pass and halts exactly at
  all-done.
- Each round leaves a green git checkpoint; a forced failure can be reset to the prior
  commit and the loop resumes cleanly.

### Ablated (Lifecycle removed)
- **`run.sh` ablation:** invoke agents manually out of sequence. Expected: missed
  steps (e.g. Round-1 scope-only skipped), inconsistent handoffs, non-reproducible runs.
- **git-checkpoint ablation:** disable per-round commits. Expected: a mid-round
  failure leaves the repo in a half-built state with **no clean restore point** — the
  "breaks working code on resume" signature (F2).

### Measured delta
- **One-command completeness:** end-to-end pass with a single command — yes (baseline)
  vs. no/manual (ablated).
- **Recoverability:** after an injected failure, clean restore to last-green — yes
  (baseline) vs. no (ablated).
- **Reproducibility:** two runs from the same brief follow the same sequence — yes
  (baseline) vs. divergent (ablated).

### Pass criteria
Passes if removing `run.sh` breaks single-command end-to-end execution **and**
removing git checkpoints removes the ability to cleanly recover from an injected
mid-round failure.

### Dead-weight signal
If the loop runs identically and recovers cleanly without `run.sh` or git checkpoints,
that orchestration/checkpointing isn't earning its place.

**Build day:** D3 sets up `bootstrap.sh`/`init.sh`; `run.sh` + smoke test land D8–D9;
validation on a real target D9; this is the component the Definition of Done's
"works on a real target" checklist tests directly.
