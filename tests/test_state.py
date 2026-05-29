"""TDD tests for harness_lib.state — Component 2 (State).

State is the loop's memory and terminator:
- feature_list.json: what's true (Planner inits entries; Generator flips `passes`).
- progress.md: what happened (Generator appends; never rewritten).

The hard rules from CLAUDE.md are enforced mechanically here where possible:
never clobber an existing feature list, never let `flip_pass` rewrite a test, and a
deterministic all-done terminator.
"""

import json
from pathlib import Path

import pytest

from harness_lib import state


def _features():
    return [
        {
            "id": "F-001",
            "title": "reset password",
            "spec_ref": "spec.md#f-001",
            "test": "tests/test_reset.py::test_flow",
        },
        {
            "id": "F-002",
            "title": "list invoices",
            "spec_ref": "spec.md#f-002",
            "test": "tests/test_inv.py::test_list",
        },
    ]


# ---- init_feature_list (Planner) ----

def test_init_writes_all_entries_todo_and_unpassed(tmp_path: Path):
    fp = tmp_path / "feature_list.json"
    state.init_feature_list(fp, _features())
    data = json.loads(fp.read_text())
    assert [e["id"] for e in data] == ["F-001", "F-002"]
    assert all(e["status"] == "todo" for e in data)
    assert all(e["passes"] is False for e in data)
    assert all(e["round_completed"] is None for e in data)


def test_init_preserves_required_schema_fields(tmp_path: Path):
    fp = tmp_path / "feature_list.json"
    state.init_feature_list(fp, _features())
    e = json.loads(fp.read_text())[0]
    assert set(e) == {"id", "title", "spec_ref", "test", "status", "passes", "round_completed"}


def test_init_refuses_to_clobber_nonempty_list(tmp_path: Path):
    fp = tmp_path / "feature_list.json"
    state.init_feature_list(fp, _features())
    with pytest.raises(state.StateError):
        state.init_feature_list(fp, _features())  # second init would destroy state


def test_init_allows_writing_over_empty_file(tmp_path: Path):
    fp = tmp_path / "feature_list.json"
    fp.write_text("[]")  # bootstrap.sh stamps an empty list
    state.init_feature_list(fp, _features())
    assert len(json.loads(fp.read_text())) == 2


def test_init_rejects_duplicate_ids(tmp_path: Path):
    fp = tmp_path / "feature_list.json"
    dup = _features() + [{"id": "F-001", "title": "x", "spec_ref": "y", "test": "z"}]
    with pytest.raises(state.StateError):
        state.init_feature_list(fp, dup)


def test_init_rejects_missing_required_field(tmp_path: Path):
    fp = tmp_path / "feature_list.json"
    bad = [{"id": "F-001", "title": "x"}]  # missing spec_ref + test
    with pytest.raises(state.StateError):
        state.init_feature_list(fp, bad)


# ---- flip_pass (Generator) ----

def test_flip_pass_marks_done_passing_with_round(tmp_path: Path):
    fp = tmp_path / "feature_list.json"
    state.init_feature_list(fp, _features())
    state.flip_pass(fp, "F-001", round_no=1)
    e = next(x for x in json.loads(fp.read_text()) if x["id"] == "F-001")
    assert e["passes"] is True
    assert e["status"] == "done"
    assert e["round_completed"] == 1


def test_flip_pass_preserves_other_fields_and_other_entries(tmp_path: Path):
    fp = tmp_path / "feature_list.json"
    state.init_feature_list(fp, _features())
    before = json.loads(fp.read_text())
    state.flip_pass(fp, "F-001", round_no=2)
    after = json.loads(fp.read_text())
    f1_before = next(x for x in before if x["id"] == "F-001")
    f1_after = next(x for x in after if x["id"] == "F-001")
    # immutable fields untouched
    for k in ("id", "title", "spec_ref", "test"):
        assert f1_after[k] == f1_before[k]
    # other entry fully untouched
    f2_before = next(x for x in before if x["id"] == "F-002")
    f2_after = next(x for x in after if x["id"] == "F-002")
    assert f2_after == f2_before


def test_flip_pass_unknown_id_raises(tmp_path: Path):
    fp = tmp_path / "feature_list.json"
    state.init_feature_list(fp, _features())
    with pytest.raises(state.StateError):
        state.flip_pass(fp, "F-999", round_no=1)


# ---- all_done (terminator) ----

def test_all_done_false_when_any_unpassed(tmp_path: Path):
    fp = tmp_path / "feature_list.json"
    state.init_feature_list(fp, _features())
    state.flip_pass(fp, "F-001", round_no=1)
    assert state.all_done(fp) is False


def test_all_done_true_when_all_passed(tmp_path: Path):
    fp = tmp_path / "feature_list.json"
    state.init_feature_list(fp, _features())
    state.flip_pass(fp, "F-001", round_no=1)
    state.flip_pass(fp, "F-002", round_no=1)
    assert state.all_done(fp) is True


def test_all_done_false_on_empty_list(tmp_path: Path):
    fp = tmp_path / "feature_list.json"
    fp.write_text("[]")
    assert state.all_done(fp) is False  # no features != finished project


# ---- append_progress (Generator, append-only) ----

def test_append_progress_creates_and_appends(tmp_path: Path):
    pp = tmp_path / "progress.md"
    state.append_progress(pp, "round 1: built F-001", round_no=1)
    text = pp.read_text()
    assert "F-001" in text


def test_append_progress_preserves_prior_content(tmp_path: Path):
    pp = tmp_path / "progress.md"
    state.append_progress(pp, "first block", round_no=1)
    state.append_progress(pp, "second block", round_no=2)
    text = pp.read_text()
    assert "first block" in text and "second block" in text
    assert text.index("first block") < text.index("second block")  # chronological
