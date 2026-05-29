# Component 7 — Generator (agent)

**Layer:** Dev loop (dynamic)
**Job:** Build features from spec.
**Runs:** Per feature, inside each round.
**Prompt file:** `agents/generator.md` (Human-owned template, edit before a run).

## What it writes / touches

| Subsystem | Access | What |
|-----------|--------|------|
| Instructions | READ | `spec.md`, `CLAUDE.md` |
| Scope | READ | `sprint-contract.md` (its fence for the round) |
| State | READ+WRITE | reads both; flips `passes` in `feature_list.json`; appends `progress.md` |
| Verification | READ (runs) | executes `init.sh` for mechanical proof |
| Lifecycle | WRITE | git commits (checkpoints) |

## Refined build plan

Per the flowchart, for each feature in the current `sprint-contract.md` the Generator:

1. **reads** `spec.md` + `sprint-contract.md` + `feature_list.json` + `progress.md`;
2. **builds code** for the contracted feature (TDD: failing test first, per `CLAUDE.md`);
3. **runs `init.sh`** — mechanical proof ([Verification](03-verification.md));
4. **git commit** — checkpoint ([Lifecycle](05-lifecycle.md)), only when green;
5. **updates `feature_list.json`** — flips `passes: true` **only** after `init.sh` is green;
6. **appends `progress.md`** — what happened this round (append-only).

- **Boundaries:** builds only what `sprint-contract.md` names; never writes `spec.md`,
  `feedback.md`, or the next contract; never deletes/rewrites tests to force a pass.
- **Prompt (`agents/generator.md`) must encode:** the 6-step loop above, the
  single-writer rules, the "no green → no done" gate, and the protected-branch rule.

## Component-isolation report (ablation study)

> The Generator's *value* is verified through the components it depends on; the
> ablations below isolate the Generator's own discipline.

### Hypothesis
A Generator constrained to the contract, gated by `init.sh`, and logging to State
produces green, auditable, resumable progress — one vertical slice at a time.

### Baseline (Generator discipline present)
- Only contracted features change; every `done` flip is backed by a green `init.sh`
  and a git checkpoint; `progress.md` reflects each round.

### Ablated (discipline removed)
- **Gate ablation:** allow flipping `passes: true` without running `init.sh`.
  Expected: features marked done with red/absent tests (F4).
- **Logging ablation:** forbid `progress.md` appends. Expected: next session
  re-discovers state and may break working code (F2).
- **Scope ablation:** ignore `sprint-contract.md`. Expected: horizontal sprawl, many
  `in_progress`, few `done` (F3).

### Measured delta
- **False done:** done-but-failing features — 0 (baseline) vs. >0 (gate ablated).
- **Resume damage:** regressions on resume — 0 (baseline) vs. >0 (logging ablated).
- **Completion shape:** done/in_progress ratio — high (baseline) vs. low (scope ablated).

### Pass criteria
Passes if each ablated discipline reproduces its mapped failure mode (F4 / F2 / F3)
that the disciplined Generator prevents.

### Dead-weight signal
If quality, resumability, and completion shape are unchanged with a discipline
removed, that discipline isn't pulling weight.

**Build day:** D7–D8 (Generator agent + isolation report); first exercised in the ~D3
vertical-slice smoke test.
