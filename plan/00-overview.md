# Refined Plan — Overview & Index

> Source: `agentic_harness_design_v3.pdf`. This folder refines that design into one
> document **per component**, each carrying its own **component-isolation report**
> (ablation study). A component is not a single file — every entry below lists the
> full set of files it owns.

## The two layers

| Layer | What it is | Members |
|-------|-----------|---------|
| **Layer 1 — 5-tuple** | Static files on disk (the kitchen) | Instructions, State, Verification, Scope, Lifecycle |
| **Layer 2 — Dev loop** | Three agents taking turns (the cooks) | Planner, Generator, Evaluator |

Agents never talk directly. **Files are the only bridge.** Each agent owns exactly
one subsystem's writes (single-writer ownership) — this removes ambiguity about who
changed what and makes every run auditable.

## The five failure modes this harness counters

| # | Failure mode | Primary counter-component |
|---|--------------|---------------------------|
| F1 | Context lost between sessions | [State](02-state.md), [Instructions](01-instructions.md) |
| F2 | Agent can't resume cleanly | [Verification](03-verification.md) (`init.sh`), [State](02-state.md) |
| F3 | No quality control across rounds/projects | [Verification](03-verification.md) (`feedback.md`), [Evaluator](08-agent-evaluator.md) |
| F4 | Marks features done without testing | [Verification](03-verification.md), [Scope](04-scope.md) |
| F5 | Token balloon from re-discovery | [Instructions](01-instructions.md), [State](02-state.md) |

## Component index

| # | Component | Layer | Files owned | Doc |
|---|-----------|-------|-------------|-----|
| 1 | Instructions | 5-tuple | `CLAUDE.md`, `spec.md` | [01](01-instructions.md) |
| 2 | State | 5-tuple | `feature_list.json`, `progress.md` | [02](02-state.md) |
| 3 | Verification | 5-tuple | `init.sh`, `feedback.md` | [03](03-verification.md) |
| 4 | Scope | 5-tuple | `sprint-contract.md` | [04](04-scope.md) |
| 5 | Lifecycle | 5-tuple | `bootstrap.sh`, `run.sh`, git history | [05](05-lifecycle.md) |
| 6 | Planner | Dev loop | writes `spec.md`, inits `feature_list.json` | [06](06-agent-planner.md) |
| 7 | Generator | Dev loop | writes code + git, flips test passes, appends `progress.md` | [07](07-agent-generator.md) |
| 8 | Evaluator | Dev loop | writes `feedback.md`, `sprint-contract.md` | [08](08-agent-evaluator.md) |

## Ownership matrix (locked vs. editable)

| File | Owner / writer | Human hand-edit? |
|------|----------------|------------------|
| `CLAUDE.md` | Human | **Yes** — this is your config |
| `agents/*.md`, `bootstrap.sh`, `init.sh`, `run.sh` | Human (template) | **Yes** — before a run, not during |
| `spec.md` | Planner | No |
| `feature_list.json` | Planner inits; Generator flips passes | No — never delete/rewrite tests |
| `progress.md` | Generator (append-only) | No |
| `sprint-contract.md`, `feedback.md` | Evaluator | No |
| code + git history | Generator | Via the agent, not by hand |

## What a component-isolation report is

An **ablation test, one per component**: run the loop with the component's rule in
place, then again with it removed, and confirm the agent's behaviour changes in
**exactly** the way that rule was designed to produce. It is the evidence each piece
of scaffolding earns its place — *if removing a rule changes nothing, the rule is
dead weight and gets cut.* Every component doc below ends with this study in a
common shape:

1. **Hypothesis** — the behaviour the rule is supposed to cause.
2. **Baseline (rule present)** — expected observation.
3. **Ablated (rule removed)** — what to delete/disable, and expected regression.
4. **Measured delta** — the concrete, observable difference that proves causation.
5. **Pass criteria** — the report "passes" only if the delta appears.
6. **Dead-weight signal** — what a null result (cut the rule) would look like.

## Build timeline (from the doc)

~41 hrs over 2 weeks. 3.5 hrs/day front half, 5 hrs/day back half. Start 1 Jun, end 15 Jun.

| Phase | Days | Hrs | Exit criteria |
|-------|------|-----|---------------|
| Foundation | D1–D6 | 21 | `CLAUDE.md`, state schemas, `bootstrap.sh` + `init.sh` runnable + isolation report per component |
| Agents | D7–D8 | 10 | 3 agent prompts + manual dry-run end-to-end + isolation report per agent |
| Wired + Validated | D9–D10 | 10 | `run.sh` works on a real target, README + manager writeup |

**Definition of done** (ships when both hold, not when the calendar runs out):
- every one of the 5 components passes its component-isolation report; **and**
- `run.sh` drives Planner → Generator → Evaluator end-to-end on a throwaway target
  and produces, in a single pass: code + git commits, an updated
  `feature_list.json`, a `feedback.md`, and the next `sprint-contract.md`.
- includes git best practices + unit-test best practices.

**Highest risk:** the Evaluator (D8) — reliable judgmental grading + scope-setting is
the least de-risked part. Plan is effort-boxed, not date-boxed. A one-feature vertical
slice runs through all three agents by ~D3 as an early smoke test.
