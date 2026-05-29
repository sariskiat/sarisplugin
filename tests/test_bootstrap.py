"""Mechanical ablation evidence for Component 5 (Lifecycle) — bootstrap.sh.

bootstrap.sh must scaffold the empty state + git skeleton, and be idempotent: a second
run must never clobber agent-owned state that has since been populated.
"""

import json
import subprocess
from pathlib import Path

HARNESS = Path(__file__).parent.parent
BOOTSTRAP = HARNESS / "bootstrap.sh"


def _bootstrap(target: Path):
    return subprocess.run(
        ["bash", str(BOOTSTRAP), str(target)],
        capture_output=True,
        text=True,
        check=True,
    )


def test_bootstrap_scaffolds_empty_state_and_git(tmp_path: Path):
    _bootstrap(tmp_path)
    for f in ("CLAUDE.md", "init.sh", "feature_list.json", "progress.md", "spec.md"):
        assert (tmp_path / f).exists(), f"missing {f}"
    assert (tmp_path / ".git").is_dir()
    # Evaluator-owned files are NOT stamped at bootstrap
    assert not (tmp_path / "sprint-contract.md").exists()
    assert not (tmp_path / "feedback.md").exists()
    # feature_list starts as an empty list
    assert json.loads((tmp_path / "feature_list.json").read_text()) == []


def test_bootstrap_is_idempotent_and_never_clobbers_state(tmp_path: Path):
    _bootstrap(tmp_path)
    # simulate the Planner populating state after the first bootstrap
    populated = [{"id": "F-001", "title": "x", "spec_ref": "s", "test": "t",
                  "status": "todo", "passes": False, "round_completed": None}]
    (tmp_path / "feature_list.json").write_text(json.dumps(populated))
    (tmp_path / "progress.md").write_text("# real progress\nround 1 happened\n")

    _bootstrap(tmp_path)  # second run must not destroy the above

    assert json.loads((tmp_path / "feature_list.json").read_text()) == populated
    assert "round 1 happened" in (tmp_path / "progress.md").read_text()
