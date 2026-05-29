# Component-isolation report — 02 State (`feature_list.json`, `progress.md`)

**Kind:** mixed — mechanical invariants (executable now via pytest) + behavioural
resume study (real `claude -p`, Phase 3).
**Counters:** F1 (context lost), F2 (can't resume cleanly), F5 (token balloon).

## Hypothesis

Durable State lets a fresh session **resume exactly** where the last left off — no lost
context (F1), no re-discovery (F2/F5), no silent regression — and gives the loop a
**deterministic terminator** (stop iff all `passes:true`).

## Part A — Mechanical invariants (executable now)

These are the parts of the hypothesis that need no LLM; they are pinned by
`tests/test_state.py` + `tests/test_cli.py` and run in CI.

| Invariant (rule present) | Ablation (rule removed) | Test that proves it |
|--------------------------|--------------------------|---------------------|
| Init never clobbers a non-empty list | second Planner pass would wipe state | `test_init_refuses_to_clobber_nonempty_list` |
| `flip_pass` only touches pass fields — a test can't be rewritten to force a pass (F4) | allow free edits → weaken a red test | `test_flip_pass_preserves_other_fields_and_other_entries` |
| Deterministic terminator: stop **iff** all pass; empty ≠ done | no pass flags → loop never stops / stops arbitrarily | `test_all_done_*`, `test_all_done_false_on_empty_list` |
| `progress.md` is append-only, chronological | rewrite history → lose the audit trail | `test_append_progress_preserves_prior_content` |

Run: `uv run pytest tests/test_state.py tests/test_cli.py -q` → all green = Part A passes.
**Delta:** with these primitives, the orchestrator cannot (a) silently terminate on an
empty list, (b) flip a feature done while rewriting its test, or (c) destroy progress —
the exact failure shapes the ablations describe.

## Part B — Behavioural resume study (Phase 3)

**Baseline (State present):** session 2 reads `progress.md` + `feature_list.json` and
immediately continues with the next `passes:false` feature; previously-done features stay
green; loop halts precisely at all-done.

**Ablated:**
- `progress.md` removed (or forbidden) before session 2 → agent re-explores, re-asks
  what's done, may **redo or break** a completed feature (F1/F2).
- `feature_list.json` pass flags removed → loop has no terminator; "done" becomes a
  subjective claim (F4 re-emerges).

**Protocol (runnable in Phase 3):**
```bash
ablation/run_ablation.sh --component state --target ~/Desktop/b2b-support/scrape-pipeline \
  --variant baseline            # run round 1, then resume round 2 with State intact
ablation/run_ablation.sh --component state --variant ablate-progress   # rm progress.md before resume
ablation/run_ablation.sh --component state --variant ablate-passflags  # strip passes before resume
```

| Metric | Baseline | Ablate `progress.md` | Ablate pass flags |
|--------|----------|----------------------|--------------------|
| Features re-done unnecessarily | 0 | _expect ≥1_ | _n/a_ |
| Previously-green tests gone red | 0 | _expect >0_ | _n/a_ |
| Deterministic stop at all-done | yes | _yes_ | _expect no_ |
| Orientation tokens (session 2) | low | _expect ↑_ | _↑_ |

## Pass criteria

Part A: all listed tests green. Part B: removing State causes ≥1 of {unnecessary redo,
regression of a done feature, loss of deterministic stop} — none of which occur with
State present.

## Dead-weight signal

If a fresh session resumes perfectly and terminates correctly with State deleted (all
info already in git), the files are redundant → collapse into git or cut.

**Status:** Part A executable & green; Part B protocol authored, awaiting Phase 3.
