# Component 2 — State

**Layer:** 5-tuple (static)
**Purpose:** What's true + what happened.
**Counters:** F1 (context lost between sessions), F2 (can't resume cleanly), F5 (token balloon).

## Files owned

| File | Owner / writer | Hand-edit? | Role |
|------|----------------|------------|------|
| `feature_list.json` | Planner **inits**; Generator **flips passes** | No — never delete/rewrite tests | What's true: the canonical checklist of features + their pass state. Also the loop's terminator. |
| `progress.md` | Generator (**append-only**) | No | What happened: a running, chronological log of each round's work. |

> Two writers touch `feature_list.json` but never the same field: the Planner creates
> entries (once), the Generator only **flips a feature's pass flag** as tests go green.
> Neither deletes nor rewrites tests. This is the one shared-file exception to
> single-writer ownership, and it is disciplined by field, not by file.

## Refined build plan

### `feature_list.json` — what's true (and the loop gate)
- Created **empty** by `bootstrap.sh`, **populated** by the Planner from `spec.md`.
- Each feature maps 1:1 to a `spec.md` feature.
- Suggested schema per entry:
  ```json
  {
    "id": "F-001",
    "title": "User can reset password via email link",
    "spec_ref": "spec.md#password-reset",
    "test": "tests/test_password_reset.py::test_reset_flow",
    "status": "todo",          // todo | in_progress | done
    "passes": false,           // flipped true by Generator when init.sh proves it
    "round_completed": null
  }
  ```
- **Loop terminator:** the run loop ends when **every** entry has `passes: true`.
  This is the diamond in the flowchart (`feature_list.json all "done"?`).
- **Hard rule:** never delete or rewrite a test to make a feature pass. A red test
  stays red until the code is right (defends F4).

### `progress.md` — what happened
- **Append-only.** Each round appends a dated block: which features were touched,
  what `init.sh` reported, the commit hash, and any blockers.
- On resume, this is the first thing read so the agent picks up where it left off
  instead of re-discovering state (defends F2, F5).
- Never rewritten or compacted by hand — history is the audit trail.

### Who reads/writes
- **Planner:** WRITE (init `feature_list.json`).
- **Generator:** READ+WRITE both (flips passes in `feature_list.json`, appends `progress.md`).
- **Evaluator:** READ `feature_list.json` (to grade against what's claimed done).

## Component-isolation report (ablation study)

### Hypothesis
Durable State files let a fresh session **resume exactly** where the last left off —
no lost context (F1), no re-discovery (F2/F5), no silent regression of completed work.

### Baseline (State present)
- New session reads `progress.md` + `feature_list.json` and immediately continues with
  the next `passes: false` feature.
- Previously-`done` features stay green; no rework of finished features.
- Loop halts precisely when all entries are `passes: true`.

### Ablated (State removed)
- **`progress.md` ablation:** delete it (or forbid reading it) before session 2.
  Expected: agent re-explores, re-asks what's done, and may **redo or break a
  completed feature** (F1/F2 signatures).
- **`feature_list.json` ablation:** remove the pass flags / the file. Expected: the
  loop has no terminator — it either never stops or stops arbitrarily; "done" becomes
  a subjective claim (F4 re-emerges).

### Measured delta
- **Resume correctness:** features re-done unnecessarily — 0 (baseline) vs. ≥1 (ablated).
- **Regressions:** previously-green tests that go red — 0 (baseline) vs. >0 (ablated).
- **Termination:** loop stops at exactly all-done (baseline) vs. non-deterministic stop (ablated).
- **Tokens:** orientation tokens on session 2 — low (baseline) vs. spiked (ablated).

### Pass criteria
Passes if removing State causes at least one of: an unnecessary redo, a regression of
a `done` feature, or loss of a deterministic stop condition — none of which occur with
State present.

### Dead-weight signal
If the agent resumes perfectly and terminates correctly with State deleted (e.g.
because all info already lives in git), the files are redundant — collapse into git or cut.

**Build day:** D2 (State files / schemas); exercised by the ~D3 vertical-slice smoke test.
