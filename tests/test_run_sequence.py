"""Mechanical ablation evidence for Component 5 (Lifecycle) — run.sh sequencing.

run.sh --dry-run drives the full flowchart sequence WITHOUT calling claude or init.sh,
so the orchestration order is testable for free. This is the executable half of the
"one-command, reproducible sequence" hypothesis (the F1/F2/recoverability half is
behavioural, Phase 3).
"""

import re
import subprocess
from pathlib import Path

HARNESS = Path(__file__).parent.parent
RUN = HARNESS / "run.sh"


def _dry_run(target: Path, rounds: int):
    return subprocess.run(
        ["bash", str(RUN), str(target), "--dry-run", "--max-rounds", str(rounds)],
        capture_output=True,
        text=True,
    )


def test_dry_run_follows_flowchart_sequence(tmp_path: Path):
    result = _dry_run(tmp_path, rounds=2)
    assert result.returncode == 0, result.stderr
    markers = re.findall(
        r"DRYRUN (BOOTSTRAP|AGENT=\w+ ROUND=\d+|GATE ROUND=\d+)", result.stdout
    )

    # bootstrap -> planner(once) -> evaluator round-1 scope, before any generator
    assert markers[0] == "BOOTSTRAP"
    assert markers[1] == "AGENT=planner ROUND=0"
    assert markers[2] == "AGENT=evaluator ROUND=1"

    # two rounds, each: generator -> gate -> evaluator, in that order
    for r in (1, 2):
        i_gen = markers.index(f"AGENT=generator ROUND={r}")
        i_gate = markers.index(f"GATE ROUND={r}")
        assert i_gen < i_gate, f"generator must precede gate in round {r}"

    # the loop actually iterates max-rounds times
    assert "AGENT=generator ROUND=1" in markers
    assert "AGENT=generator ROUND=2" in markers
    assert markers.index("AGENT=generator ROUND=1") < markers.index("AGENT=generator ROUND=2")


def test_dry_run_planner_runs_once_only(tmp_path: Path):
    result = _dry_run(tmp_path, rounds=3)
    planner_runs = result.stdout.count("DRYRUN AGENT=planner")
    assert planner_runs == 1, "Planner must run exactly once per project"
