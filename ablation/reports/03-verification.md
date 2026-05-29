# Component-isolation report — 03 Verification (`init.sh`, `feedback.md`)

**Kind:** mixed — `init.sh` gate is mechanical (executable now); `feedback.md` quality
control is behavioural (Phase 3, tied to the Evaluator).
**Counters:** F4 (marks done without testing), F3 (no cross-round quality control), F2 (clean resume).

## Hypothesis

Mechanical proof (`init.sh`) makes "done" mean "tests pass", not "agent says so" (F4).
Judgmental proof (`feedback.md`) catches quality drift tests miss (F3).

## Part A — `init.sh` gate (executable now)

**Baseline (gate present):** a feature can flip to `passes:true` only after `init.sh`
exits 0. **Ablated (gate removed):** the Generator self-declares done → features marked
done while tests are red/absent (F4).

This is proven deterministically by `tests/test_init_gate.py`, which runs the real
`templates/init.sh` against two fixtures:

| Fixture | Suite | `init.sh` exit | Meaning |
|---------|-------|----------------|---------|
| `tests/fixtures/green` | passing | **0** | gate lets the flip happen |
| `tests/fixtures/red` | failing | **non-zero** | gate BLOCKS the flip — false-done impossible |

Run: `uv run pytest tests/test_init_gate.py -q` → both green (~4s).
**Measured delta:** with the gate, a red suite forces a non-zero exit, so the
orchestrator's `flip_pass` is never reached on red tests. Remove the gate (ignore the
exit code) and the red fixture would be marked done → the F4 signature.

## Part B — `feedback.md` quality control (Phase 3)

**Baseline (present):** each round produces a `feedback.md` naming concrete issues that
shape the next contract; regressions are caught the round they appear.
**Ablated (skip Evaluator grading):** quality drifts across rounds with nothing catching
it; shallow implementations accumulate (F3 signature).

**Protocol (Phase 3):**
```bash
ablation/run_ablation.sh --component verification --target ~/Desktop/b2b-support/scrape-pipeline \
  --variant baseline           # full loop, Evaluator writes feedback.md each round
ablation/run_ablation.sh --component verification --variant ablate-feedback  # skip grading
```
Inject a deliberate shallow implementation in round N; measure whether it is flagged.

| Metric | Baseline | Ablate `feedback.md` |
|--------|----------|----------------------|
| False "done" (done but red on re-check) | 0 | _n/a (gate covers this)_ |
| Escaped quality issues surviving ≥2 rounds | ~0 | _expect rising_ |

## Pass criteria

Part A: red fixture makes `init.sh` exit non-zero while green exits 0 (both tests green).
Part B: removing `feedback.md` lets ≥1 quality regression survive a round it would
otherwise be flagged in.

## Dead-weight signal

If "done" features are always genuinely green even without `init.sh`, or quality never
drifts without `feedback.md`, that half of Verification isn't earning its place.

**Status:** Part A executable & green; Part B protocol authored, awaiting Phase 3.
