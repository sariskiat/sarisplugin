# agentic-harness

A harness for **long-running application development** by autonomous agents.
It refines the design in `agentic_harness_design_v3.pdf` (see `plan/`) into a
runnable system.

## The idea

Two layers, with **files as the only bridge** between agents (single-writer
ownership — every change is auditable):

- **Layer 1 — the 5-tuple** (static files on disk): Instructions, State,
  Verification, Scope, Lifecycle.
- **Layer 2 — the dev loop** (three agents taking turns): **Planner → Generator
  → Evaluator**, each run as a headless `claude -p` invocation seeded with its
  prompt in `agents/`.

The loop runs until every feature in `feature_list.json` has `passes: true`.

## Status

Under construction — built one component at a time, each on its own branch/worktree,
each shipping a component-isolation (ablation) report under `ablation/reports/`.
See `plan/00-overview.md` for the full index and `ablation/README.md` for the
ablation methodology.

## Layout (target)

```
CLAUDE.md / templates/   standing rules + per-target file templates (Instructions, State, Scope)
agents/                  planner.md, generator.md, evaluator.md  (the dev-loop prompts)
bootstrap.sh             one-time: scaffold empty state + git init into a target repo
init.sh                  mechanical proof: deps + tests + lint (template stamped into target)
run.sh                   orchestration: drive Planner -> Generator -> Evaluator until all-done
harness_lib/             python helpers (state I/O, terminator) — run via `uv run`
scripts/                 timeout.sh (portable), worktree.sh (per-component dev branches)
ablation/                methodology, runner, and the 8 isolation reports
```

## Quickstart — run the loop on a target

```bash
# 1. one-time scaffold into a target repo (idempotent; never clobbers state)
./bootstrap.sh /path/to/target

# 2. drive Planner -> Generator -> Evaluator until every feature passes
./run.sh /path/to/target --brief "what to build" --max-rounds 5

# preview the orchestration sequence without spending tokens:
./run.sh /path/to/target --dry-run --max-rounds 2
```

Each agent is a headless `claude -p` run seeded with its prompt from `agents/`. Per-agent
JSON (incl. token usage + cost) is archived under the target's `.harness/round-*/`.

## Running an ablation

```bash
# run one variant in a fresh, context-free clone of the target and capture metrics
./ablation/run_ablation.sh --component generator --variant baseline \
    --target /path/to/target --max-rounds 2
./ablation/run_ablation.sh --component generator --variant ablate-gate ...
# results (state files, git log, gate rc, token/cost summary) land in ablation/results/<component>/<variant>/
```

The eight reports live in `ablation/reports/`. Mechanical ablations are also pinned as
unit tests (the `init.sh` gate, bootstrap idempotency, run.sh sequence, State invariants).

## Running the build's own tests

```bash
uv run pytest            # full suite (26 tests)
uv run ruff check .      # lint
```
