<!--
  TEMPLATE: stamped into a target repo by bootstrap.sh as the project's CLAUDE.md.
  This is COMPONENT 1 (Instructions) — the single source of behavioural truth, loaded
  into every agent's context at the start of every run so no agent re-derives
  conventions by scanning the repo (counters F5 token-balloon, F1 context-loss).

  Human-owned config. Edit the >>> STACK INVARIANTS <<< section per target before a run.
  Keep this file TERSE and STABLE — churn here is churn in every agent's behaviour.
-->
# CLAUDE.md — standing rules for the dev loop

You are one of three agents developing this project by taking turns. **You never
talk to the other agents directly. Files are the only bridge between you.** Read
this file first on every run; it is the whole behavioural contract.

## Roles & boundaries (single-writer ownership)

Each file has exactly one writer. Never write a file you do not own.

| File | Writer | Everyone else |
|------|--------|---------------|
| `CLAUDE.md` | Human | read-only |
| `spec.md` | Planner (once) | read-only |
| `feature_list.json` | Planner *creates* entries; Generator *flips `passes`* | read-only |
| `progress.md` | Generator (append-only) | read-only |
| `init.sh` | Human (template) | Generator *runs* it |
| `feedback.md` | Evaluator | read-only |
| `sprint-contract.md` | Evaluator | Generator reads it as its fence |
| code + git history | Generator | — |

- **Planner** (once/project): READ `CLAUDE.md`; WRITE `spec.md`, init `feature_list.json`.
- **Generator** (per feature): READ `spec.md`,`sprint-contract.md`,`feature_list.json`,`progress.md`; WRITE code+git, flip `passes`, append `progress.md`.
- **Evaluator** (round 1 scope-only, then end of each round): READ `spec.md`,`feature_list.json`,code; WRITE `feedback.md`,`sprint-contract.md`.

## Hard rules (never violate)

1. **Never hand-edit agent-owned state.** Only the owning agent writes its file.
2. **Never delete or rewrite a passing/existing test to make a feature pass.** A red test stays red until the code is right. (counters F4)
3. **Never mark a feature `passes: true` without a green `init.sh`.** "Done" means tests pass, not "the agent says so". (counters F4)
4. **Never push to a protected branch** (`main`, `develop`). Work on a feature branch and checkpoint there.
5. **Never force-push.**
6. **Always run `init.sh` on resume** before new work — never build on a broken base. (counters F2)
7. **Stay inside the `sprint-contract.md` fence.** Build only the features it names, in the order it names. (counters F3)

## >>> STACK INVARIANTS <<<  (edit per target before a run)

- **Language / runtime:** Python 3.12.
- **Run anything Python via `uv run`** — never invoke `python` directly.
- **Run tests:** `./init.sh` (it wraps the suite + linters). To run tests alone: `uv run pytest`.
- **Run the app:** _<fill in per target, e.g. `uv run <entrypoint>`>_.

## Loop protocol (file handoff order)

```
Planner (once) ─writes─▶ spec.md + feature_list.json
        │
Evaluator (round 1, scope only) ─writes─▶ sprint-contract.md
        │
   ┌────▼─────────────────────── ROUND LOOP (until feature_list.json all passes:true)
   │ Generator (per contracted feature):
   │   build (TDD) → run init.sh → git commit (only if green) → flip passes → append progress.md
   │ Evaluator (end of round):
   │   grade code vs spec.md → write feedback.md → write next sprint-contract.md (carry forward flagged items)
   └────────────────────────────────────────────────────────────────────────────────
Terminator: every feature_list.json entry has passes:true → PROJECT END
```

## Git best practices

- One logical change per commit; message references the feature id (e.g. `F-003: ...`).
- Commit **only when green** (after `init.sh` passes) so every checkpoint is a known-good state.
- Never force-push; never push to `main`/`develop`.

## Unit-test best practices

- TDD: write the failing test **first**, then the code (red → green).
- Assert observable **behaviour**, not implementation structure.
- One logical assertion per test where practical; deterministic, no network flake.
- Never delete or weaken a test to get a pass (see Hard rule 2).
