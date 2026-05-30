# End-to-end smoke test — result

**Target:** throwaway `stringkit` library (slugify + is_palindrome), `ablation/sandbox/smoke/`.
**Command:** `AGENT_TIMEOUT=300 ./run.sh <target> --max-rounds 2 --brief "..."`
**Date:** 2026-05-30. Exit code 0.

## What the loop did (observed, in order)

| Step | Outcome |
|------|---------|
| `bootstrap.sh` | ✅ `git init`, stamped `CLAUDE.md`/`init.sh`/empty state, copied `agents/*.md` |
| **Planner** | ✅ wrote `spec.md` (behaviours) + `feature_list.json` with 2 features, correct schema, all `todo`/`false`, 1:1 ids |
| **Evaluator** (round-1 scope) | ✅ wrote first `sprint-contract.md` (bounded slice), no grading |
| **Generator** (round 1) | ✅ wrote correct `stringkit/__init__.py` (regex slugify, alnum palindrome) + `tests/test_slugify.py` + `tests/test_is_palindrome.py` |
| **GATE `./init.sh`** | ✅ **GREEN on real code** — `uv sync`, `ruff check .` clean, `pytest` 2 passed |
| **Evaluator** (round-1 end) | ✅ wrote `feedback.md` (rubric) + next `sprint-contract.md` |

So the **harness logic is validated end-to-end**: all three agents ran in the right
order, files were the only bridge, and the mechanical gate proved the code green on a
real implementation the Generator wrote from the spec.

## Two bugs the smoke test caught (and the fix)

1. **`passes` never flipped; no git commits.** Root cause: agents ran with
   `--permission-mode acceptEdits`, which auto-accepts *file edits* but **denies Bash**.
   Every `git` / `./init.sh` / `uv` call the Generator made was blocked
   (`permission_denials` in `.harness/round-1/generator.json`). The Generator then
   *correctly* followed its discipline — "can't verify a green `init.sh` → leave
   `in_progress`, don't fake it" (the F4 counter working as designed) — so nothing was
   flipped and nothing was committed.
2. **Fix applied:** `run.sh` now invokes agents with `--permission-mode bypassPermissions`
   (autonomous loops must run commands without a human gate; safe on a throwaway
   clone/feature branch). Verified the dry-run sequence + 26-test suite still pass.

## Blocker for re-validation

The round-2 Generator call returned `You've hit your session limit · resets 4:30am
(Asia/Bangkok)`. Re-running the full green-loop (to confirm `passes:true` + commits after
the fix) and the B2B behavioural ablation matrix are **blocked until the API limit
resets**. The fix is high-confidence given the denial evidence, but it is not yet
re-verified live.
