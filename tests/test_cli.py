"""TDD tests for harness_lib.cli — the shell-facing surface of State.

run.sh leans on the `all-done` exit code as the loop terminator (0 = stop, 1 =
another round), so that contract is pinned here.
"""

import json
from pathlib import Path

from harness_lib import cli, state


def _seed(tmp_path: Path) -> Path:
    fp = tmp_path / "feature_list.json"
    state.init_feature_list(
        fp,
        [{"id": "F-001", "title": "t", "spec_ref": "s", "test": "x"}],
    )
    return fp


def test_all_done_exit_1_when_unfinished(tmp_path: Path):
    fp = _seed(tmp_path)
    assert cli.main(["all-done", str(fp)]) == 1


def test_all_done_exit_0_when_finished(tmp_path: Path):
    fp = _seed(tmp_path)
    state.flip_pass(fp, "F-001", round_no=1)
    assert cli.main(["all-done", str(fp)]) == 0


def test_flip_pass_via_cli(tmp_path: Path):
    fp = _seed(tmp_path)
    rc = cli.main(["flip-pass", str(fp), "F-001", "3"])
    assert rc == 0
    e = json.loads(fp.read_text())[0]
    assert e["passes"] is True and e["round_completed"] == 3


def test_append_progress_via_cli(tmp_path: Path):
    pp = tmp_path / "progress.md"
    rc = cli.main(["append-progress", str(pp), "2", "did the thing"])
    assert rc == 0
    assert "did the thing" in pp.read_text()
