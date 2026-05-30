# Agentic Harness — manager writeup

## What this is

A harness that lets autonomous agents develop an application over many sessions without
losing context, regressing finished work, or marking things "done" that aren't. It
implements the design in `agentic_harness_design_v3.pdf` (refined in `plan/`).

## How it works (one paragraph)

Two layers. **Layer 1** is a *5-tuple of static files* on disk — Instructions, State,
Verification, Scope, Lifecycle — that hold all durable truth. **Layer 2** is a *dev loop*
of three agents that take turns: the **Planner** turns a brief into a spec + feature
checklist (once); the **Generator** builds one bounded slice of features per round, TDD,
gated by tests; the **Evaluator** grades each round and sets the next round's scope.
Agents never talk to each other — **files are the only bridge**, and each file has exactly
one writer, so every change is auditable. The loop runs from a single command (`run.sh`)
until every feature passes.

## The five failure modes it counters

| # | Failure | Countered by |
|---|---------|--------------|
| F1 | Context lost between sessions | State (`progress.md`), Instructions (`CLAUDE.md`) |
| F2 | Can't resume cleanly | `init.sh` run on resume, git checkpoints |
| F3 | No quality control across rounds | Evaluator (`feedback.md`), Scope (`sprint-contract.md`) |
| F4 | Marks features done without testing | `init.sh` gate (non-zero on red), State pass-field discipline |
| F5 | Token balloon from re-discovery | `CLAUDE.md` standing rules, durable State |

## What was built (each its own branch + ablation report)

- **5-tuple components** (`templates/CLAUDE.md`, `spec.md`, `feature_list.json`,
  `progress.md`, `init.sh`, `feedback.md`, `sprint-contract.md`) + a Python state library
  (`harness_lib/`, TDD) that mechanically enforces the highest-stakes invariants.
- **3 agent prompts** (`agents/planner.md`, `generator.md`, `evaluator.md`).
- **Orchestration**: `bootstrap.sh` (idempotent setup), `run.sh` (drives the loop via
  headless `claude -p`), portable `scripts/timeout.sh`, `scripts/worktree.sh`.
- **Ablation suite**: `ablation/run_ablation.sh` + `summarize.py`, and one
  **component-isolation report** per component (`ablation/reports/01..08`).

## Evidence each piece earns its place (ablation)

Every component ships an ablation report: run the loop with the rule, then without, on
the same input, and confirm the behaviour changes exactly as designed. We split these:

- **Mechanical ablations run in CI today** (deterministic, no LLM): the `init.sh` gate
  blocks a red suite (F4); bootstrap is idempotent and never clobbers state; `run.sh`
  drives the exact flowchart sequence; State's terminator and pass-field discipline hold.
  All proven by `uv run pytest` (26 tests green).
- **Behavioural ablations** (token balloon, spec coverage, generator discipline,
  evaluator QC) run real `claude -p` loops and are measured with the captured
  `usage`/cost JSON. Protocols are authored and runnable; see "Validation status".

## Validation status

- **End-to-end smoke** (Definition of Done): `run.sh` drives Planner → Generator →
  Evaluator on a throwaway target. _Result: see `docs/smoke-result.md` (filled after the run)._
- **Real-target validation**: the loop points at `b2b-support/scrape-pipeline` (find
  gaps → spec → build). Behavioural ablation matrix is gated on a spend decision (each
  Opus agent call is ~$0.10–1+).

## Definition of done

Ships when (a) every component passes its isolation report, and (b) `run.sh` drives the
three agents end-to-end on a throwaway target producing code + git commits, an updated
`feature_list.json`, a `feedback.md`, and the next `sprint-contract.md` — including git
and unit-test best practices (enforced in `CLAUDE.md` + `init.sh`).
