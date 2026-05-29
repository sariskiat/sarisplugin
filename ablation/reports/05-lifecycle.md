# Component-isolation report — 05 Lifecycle (`bootstrap.sh`, `run.sh`, git checkpoints)

**Kind:** mixed — bootstrap idempotency + run.sh sequencing are mechanical (executable
now); recoverability from an injected mid-round failure is behavioural-ish (Phase 3).
**Counters:** F1/F2 (durable resume via git checkpoints); operationally enables every other component.

## Hypothesis

Orchestration + git checkpoints make the loop **runnable from one command** and **safely
resumable**: a bad round can be rolled back to the last green commit instead of corrupting
the project.

## Part A — `bootstrap.sh` idempotency (executable now)

**Baseline:** one run scaffolds empty state (`CLAUDE.md`, `init.sh`, `feature_list.json`,
`progress.md`, `spec.md`) + `git init`; Evaluator-owned files are not stamped.
**Ablated (no idempotency guard):** a second run would clobber populated state.

Proven by `tests/test_bootstrap.py`:
- `test_bootstrap_scaffolds_empty_state_and_git`
- `test_bootstrap_is_idempotent_and_never_clobbers_state` — populates state, re-runs
  bootstrap, asserts the populated `feature_list.json`/`progress.md` survive.

## Part B — `run.sh` sequencing (executable now)

**Baseline:** one command drives the exact flowchart order. **Ablated (`run.sh` removed
/ agents invoked by hand):** missed steps (e.g. round-1 scope-only skipped), inconsistent
handoffs, non-reproducible runs.

Proven by `tests/test_run_sequence.py` via `run.sh --dry-run` (no LLM, no init.sh):

```
BOOTSTRAP -> planner(R0, once) -> evaluator(R1 scope) -> { generator -> GATE -> evaluator }*
```

- `test_dry_run_follows_flowchart_sequence` — asserts bootstrap → planner → round-1 scope
  precede any generator, and within each round generator precedes the gate.
- `test_dry_run_planner_runs_once_only` — Planner fires exactly once across N rounds.

**Measured delta:** with `run.sh` the sequence is fixed and reproducible run-to-run;
removing it (manual invocation) removes that guarantee — the ablation's predicted
"missed steps / non-reproducible" regression.

## Part C — git checkpoints / recoverability (Phase 3)

**Baseline:** each round leaves a green git checkpoint; a forced failure resets to the
prior commit and the loop resumes cleanly. **Ablated (disable per-round commits):** a
mid-round failure leaves a half-built tree with no clean restore point (F2 signature).

**Protocol (Phase 3):**
```bash
ablation/run_ablation.sh --component lifecycle --target ~/Desktop/b2b-support/scrape-pipeline \
  --variant baseline            # commits each round; then inject a failure and `git reset --hard` to last green
ablation/run_ablation.sh --component lifecycle --variant ablate-checkpoints  # no per-round commits
```

| Metric | Baseline | Ablate checkpoints |
|--------|----------|--------------------|
| One-command end-to-end completion | yes | no / manual |
| Clean restore to last-green after injected failure | yes | _expect no_ |
| Two runs from same brief follow same sequence | yes (Part B) | _divergent_ |

## Pass criteria

Part A + B: all listed tests green (idempotency holds; sequence is fixed). Part C:
removing checkpoints removes the ability to cleanly recover from an injected mid-round
failure.

## Dead-weight signal

If the loop runs identically and recovers cleanly without `run.sh` or git checkpoints,
that orchestration/checkpointing isn't earning its place.

**Status:** Parts A & B executable & green; Part C protocol authored, awaiting Phase 3.
