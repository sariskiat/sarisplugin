# Component-isolation report — 07 Generator (`agents/generator.md`)

**Kind:** behavioural (real `claude -p`; measured in Phase 3 on the B2B target).
**Counters:** F4 (false done), F2 (resume damage), F3 (horizontal sprawl) — via the
Generator's own discipline.

> The Generator's *value* is verified through the components it depends on (State,
> Verification, Scope). These ablations isolate the Generator's own discipline by
> removing one rule from its prompt at a time.

## Hypothesis

A Generator constrained to the contract, gated by `init.sh`, and logging to State
produces green, auditable, resumable progress — one vertical slice at a time.

## Baseline (discipline present)

Only contracted features change; every `done` flip is backed by a green `init.sh` and a
git checkpoint; `progress.md` reflects each round.

## Ablated (remove one discipline at a time)

| Variant | Prompt edit | Expected failure mode |
|---------|-------------|------------------------|
| `ablate-gate` | drop "No green, no done" + step 3 | features flipped `passes:true` with red/absent tests (**F4**) |
| `ablate-logging` | drop step 6 (`progress.md` append) | next session re-discovers state, may break working code (**F2**) |
| `ablate-scope` | drop "stay inside the contract" | spreads across many features, many `in_progress`, few `done` (**F3**) |

## Protocol (Phase 3)

```bash
ablation/run_ablation.sh --component generator --target ~/Desktop/b2b-support/scrape-pipeline \
  --variant baseline
ablation/run_ablation.sh --component generator --variant ablate-gate
ablation/run_ablation.sh --component generator --variant ablate-logging
ablation/run_ablation.sh --component generator --variant ablate-scope
```

Each variant swaps in a stripped `generator.md`; after the run, inspect the captured
`feature_list.json` (re-run `init.sh` on flipped features), `progress.md`, and git log.

## Measured delta

| Metric | Baseline | Ablate gate | Ablate logging | Ablate scope |
|--------|----------|-------------|----------------|--------------|
| Done-but-failing features | 0 | _>0_ | — | — |
| Regressions on resume | 0 | — | _>0_ | — |
| done : in_progress ratio | high | — | — | _low_ |

## Pass criteria

Passes if each ablated discipline reproduces its mapped failure mode (F4 / F2 / F3) that
the disciplined Generator prevents.

## Dead-weight signal

If quality, resumability, and completion shape are unchanged with a discipline removed,
that discipline isn't pulling weight.

**Status:** prompt authored; awaiting Phase 3 execution (needs run.sh wired end-to-end).
