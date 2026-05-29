"""Summarize captured claude -p agent JSON into ablation metrics.

Reads <results>/agent-json/round-*/<role>.json (each a `claude -p --output-format json`
object) and reports the numbers the isolation reports tabulate:
- orientation_tokens: input tokens of the earliest agent turn (the F5 signal)
- per-role/round usage, totals, and total cost.

Usage: python ablation/summarize.py <results-dir>
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

_ROUND_RE = re.compile(r"round-(\d+)")


def _iter_agent_files(results_dir: Path):
    base = results_dir / "agent-json"
    if not base.exists():
        return
    for rnd_dir in sorted(base.glob("round-*")):
        m = _ROUND_RE.search(rnd_dir.name)
        round_no = int(m.group(1)) if m else 0
        for jf in sorted(rnd_dir.glob("*.json")):
            yield round_no, jf


def summarize(results_dir: str | Path) -> dict:
    results_dir = Path(results_dir)
    agents: list[dict] = []
    total_in = total_out = 0
    total_cost = 0.0

    for round_no, jf in _iter_agent_files(results_dir):
        try:
            data = json.loads(jf.read_text())
        except (json.JSONDecodeError, OSError):
            continue
        usage = data.get("usage", {}) or {}
        in_tok = int(usage.get("input_tokens", 0) or 0)
        out_tok = int(usage.get("output_tokens", 0) or 0)
        cost = float(data.get("total_cost_usd", 0.0) or 0.0)
        total_in += in_tok
        total_out += out_tok
        total_cost += cost
        agents.append(
            {
                "round": round_no,
                "role": jf.stem,
                "input_tokens": in_tok,
                "output_tokens": out_tok,
                "cost_usd": cost,
            }
        )

    agents.sort(key=lambda a: (a["round"], a["role"]))
    orientation = agents[0]["input_tokens"] if agents else None

    return {
        "agent_count": len(agents),
        "orientation_tokens": orientation,
        "total_input_tokens": total_in,
        "total_output_tokens": total_out,
        "total_cost_usd": total_cost,
        "agents": agents,
    }


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print("usage: summarize.py <results-dir>", file=sys.stderr)
        return 2
    print(json.dumps(summarize(argv[0]), indent=2))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
