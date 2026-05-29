"""Component 2 — State: mechanical primitives for feature_list.json and progress.md.

Single-writer ownership is a social rule (CLAUDE.md), but the two highest-stakes
invariants are enforced here mechanically:

- `init_feature_list` refuses to clobber an existing non-empty list — the Planner
  runs once and must never destroy what's true.
- `flip_pass` only ever touches the pass fields (`passes`, `status`,
  `round_completed`); it can never rewrite a feature's `test`/`title`/`spec_ref`,
  so a test cannot be silently weakened to force a pass (counters F4).

`all_done` is the loop terminator: True iff every entry is passing.
"""

from __future__ import annotations

import json
from pathlib import Path

REQUIRED_INPUT_FIELDS = ("id", "title", "spec_ref", "test")
ENTRY_FIELDS = ("id", "title", "spec_ref", "test", "status", "passes", "round_completed")


class StateError(Exception):
    """Raised when an operation would violate a State invariant."""


def _read(path: Path) -> list[dict]:
    path = Path(path)
    if not path.exists():
        return []
    raw = path.read_text().strip()
    if not raw:
        return []
    data = json.loads(raw)
    if not isinstance(data, list):
        raise StateError(f"{path} is not a JSON list")
    return data


def _write(path: Path, data: list[dict]) -> None:
    Path(path).write_text(json.dumps(data, indent=2) + "\n")


def init_feature_list(path: str | Path, features: list[dict]) -> list[dict]:
    """Planner: create feature_list.json from a list of feature specs.

    Each input feature must carry id/title/spec_ref/test. Entries are written with
    status=todo, passes=False, round_completed=None. Refuses to overwrite an existing
    non-empty list.
    """
    path = Path(path)
    if _read(path):
        raise StateError(f"{path} already has features; refusing to clobber state")

    seen: set[str] = set()
    entries: list[dict] = []
    for feat in features:
        missing = [k for k in REQUIRED_INPUT_FIELDS if k not in feat]
        if missing:
            raise StateError(f"feature {feat.get('id', '?')} missing fields: {missing}")
        fid = feat["id"]
        if fid in seen:
            raise StateError(f"duplicate feature id: {fid}")
        seen.add(fid)
        entries.append(
            {
                "id": fid,
                "title": feat["title"],
                "spec_ref": feat["spec_ref"],
                "test": feat["test"],
                "status": "todo",
                "passes": False,
                "round_completed": None,
            }
        )
    _write(path, entries)
    return entries


def load_feature_list(path: str | Path) -> list[dict]:
    return _read(Path(path))


def flip_pass(path: str | Path, feature_id: str, round_no: int) -> dict:
    """Generator: mark a feature passing/done. Only the pass fields are mutated;
    immutable fields (test/title/spec_ref) are left exactly as-is."""
    path = Path(path)
    data = _read(path)
    for entry in data:
        if entry["id"] == feature_id:
            entry["passes"] = True
            entry["status"] = "done"
            entry["round_completed"] = round_no
            _write(path, data)
            return entry
    raise StateError(f"unknown feature id: {feature_id}")


def all_done(path: str | Path) -> bool:
    """Loop terminator: True iff the list is non-empty and every entry passes."""
    data = _read(Path(path))
    if not data:
        return False
    return all(entry.get("passes") is True for entry in data)


def append_progress(
    path: str | Path,
    text: str,
    *,
    round_no: int | None = None,
    timestamp: str | None = None,
) -> None:
    """Generator: append-only block to progress.md. Never truncates prior content."""
    path = Path(path)
    header_bits = []
    if round_no is not None:
        header_bits.append(f"round {round_no}")
    if timestamp is not None:
        header_bits.append(timestamp)
    header = " — ".join(header_bits)

    block = ""
    if header:
        block += f"## {header}\n\n"
    block += text.rstrip() + "\n"

    existing = path.read_text() if path.exists() else ""
    sep = "\n" if existing and not existing.endswith("\n") else ""
    with path.open("a") as fh:
        fh.write(sep + block + "\n")
