"""Mechanical ablation evidence for Component 3 (Verification).

The init.sh gate must exit 0 iff the suite is green and non-zero when any test is
red. This is the executable proof of the F4 counter: "done" cannot mean "tests fail".
"""

import shutil
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).parent
INIT_TEMPLATE = HERE.parent / "templates" / "init.sh"


def _run_gate(fixture: str, tmp_path: Path) -> subprocess.CompletedProcess:
    dst = tmp_path / fixture
    shutil.copytree(HERE / "fixtures" / fixture, dst)
    shutil.copy(INIT_TEMPLATE, dst / "init.sh")
    (dst / "init.sh").chmod(0o755)
    return subprocess.run(
        ["bash", str(dst / "init.sh")],
        capture_output=True,
        text=True,
        timeout=180,
    )


@pytest.mark.slow
def test_gate_passes_on_green_suite(tmp_path: Path):
    result = _run_gate("green", tmp_path)
    assert result.returncode == 0, f"expected green gate to pass:\n{result.stdout}\n{result.stderr}"


@pytest.mark.slow
def test_gate_fails_on_red_suite(tmp_path: Path):
    result = _run_gate("red", tmp_path)
    assert result.returncode != 0, "red suite must make init.sh exit non-zero (F4 counter)"
