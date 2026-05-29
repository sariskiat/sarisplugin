"""Shell-facing CLI for State ops, so the orchestrator and agents use sanctioned
commands rather than hand-editing JSON.

    python -m harness_lib.cli init <feature_list.json> <features.json>
    python -m harness_lib.cli flip-pass <feature_list.json> <id> <round>
    python -m harness_lib.cli all-done <feature_list.json>      # exit 0 = all done, 1 = more rounds
    python -m harness_lib.cli append-progress <progress.md> <round> <text>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from harness_lib import state


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print(__doc__, file=sys.stderr)
        return 2
    cmd, rest = argv[0], argv[1:]

    try:
        if cmd == "init":
            fl, feats = rest
            features = json.loads(Path(feats).read_text())
            state.init_feature_list(fl, features)
            return 0

        if cmd == "flip-pass":
            fl, fid, rnd = rest
            state.flip_pass(fl, fid, int(rnd))
            return 0

        if cmd == "all-done":
            (fl,) = rest
            return 0 if state.all_done(fl) else 1

        if cmd == "append-progress":
            pp, rnd, text = rest
            state.append_progress(pp, text, round_no=int(rnd))
            return 0
    except state.StateError as exc:
        print(f"state error: {exc}", file=sys.stderr)
        return 2
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    print(f"unknown command: {cmd}", file=sys.stderr)
    return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
