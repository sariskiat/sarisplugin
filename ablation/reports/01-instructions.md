# Component-isolation report — 01 Instructions (`CLAUDE.md`, `spec.md`)

**Kind:** behavioural (real `claude -p` runs; measured in Phase 3 on the B2B target).
**Counters:** F5 (token balloon from re-discovery), F1 (context lost between sessions).

## Hypothesis

A standing `CLAUDE.md` lets the agent act correctly **without re-scanning the repo**,
cutting orientation token use and preventing convention drift across sessions.
`spec.md` makes the agent build the *specified* thing rather than guessing.

## Baseline (rule present)

- Generator session starts by reading `CLAUDE.md` + `spec.md`, then proceeds straight
  to the contracted feature.
- **Orientation tokens** (input tokens of the first turn, before the first productive
  edit) are low and roughly constant run-to-run.
- Conventions honoured identically every run: `uv run` for Python, tests via `init.sh`,
  no edits to non-owned files, no commit to a protected branch.

## Ablated (rule removed)

Two independent variants, same input (same contracted feature, same repo state):

- **`CLAUDE.md` ablation** — replace with an empty stub:
  `: > $TARGET/CLAUDE.md`
  Expected regression: agent globs/reads many files to re-derive conventions →
  **orientation tokens spike** (F5); ≥1 convention violation appears (wrong test
  command, edits a non-owned file, or commits to `main`).
- **`spec.md` ablation** — blank the spec: `: > $TARGET/spec.md`
  Expected regression: Generator builds the wrong/partial thing or stalls asking what
  to build — proving the spec, not guesswork, drives the work.

## Protocol (runnable)

```bash
# from harness root, after agents + run.sh exist (Phase 2/3)
ablation/run_ablation.sh --component instructions \
  --target ~/Desktop/b2b-support/scrape-pipeline \
  --feature F-001 \
  --variant baseline
ablation/run_ablation.sh --component instructions --feature F-001 --variant ablate-claudemd
ablation/run_ablation.sh --component instructions --feature F-001 --variant ablate-spec
```

Each variant runs in a fresh throwaway clone (`ablation/sandbox/`), captures the agent's
`--output-format json` `usage`, the resulting `feature_list.json`/`progress.md`/git log,
and `init.sh` exit code into `ablation/results/instructions/<variant>/`.

**Orientation tokens** = `usage.input_tokens` of the first agent turn.
**Violations** counted from the captured artifacts (test cmd used, files touched outside
ownership, protected-branch commits).

## Measured delta

| Metric | Baseline | Ablate `CLAUDE.md` | Ablate `spec.md` |
|--------|----------|--------------------|--------------------|
| Orientation input tokens | _pending_ | _expect ↑↑_ | _pending_ |
| Convention violations / session | _expect ~0_ | _expect ≥1_ | _pending_ |
| Builds the specified feature? | yes | (n/a) | _expect no / stalls_ |

> Results table is filled by the Phase 3 run. Report **passes** only if removing
> `CLAUDE.md` measurably increases orientation tokens **and** produces ≥1 convention
> violation the present rule prevented; and blanking `spec.md` makes the Generator build
> the wrong thing or stall.

## Pass criteria

Passes iff: orientation_tokens(ablate-claudemd) > orientation_tokens(baseline) by a
clear margin **AND** violations(ablate-claudemd) ≥ 1 while violations(baseline) == 0
**AND** the `spec.md` ablation yields a wrong-build-or-stall.

## Dead-weight signal

If the agent behaves identically and uses the same tokens with `CLAUDE.md` gone, the
file is redundant with other context → trim or cut. (Treat such a null result with
suspicion and re-check that the ablated stub was actually loaded.)

**Status:** protocol authored; awaiting Phase 3 execution (needs agents + run.sh).
