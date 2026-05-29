"""TDD for ablation/summarize.py — turns captured claude -p JSON into the metrics the
isolation reports tabulate (orientation tokens, per-role usage, total cost)."""

import json
from pathlib import Path

from ablation import summarize


def _write_agent_json(root: Path, round_no: int, role: str, in_tok: int, out_tok: int, cost: float):
    d = root / "agent-json" / f"round-{round_no}"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{role}.json").write_text(
        json.dumps(
            {
                "result": "ok",
                "total_cost_usd": cost,
                "usage": {"input_tokens": in_tok, "output_tokens": out_tok},
            }
        )
    )


def test_summary_reports_orientation_tokens_and_cost(tmp_path: Path):
    _write_agent_json(tmp_path, 0, "planner", in_tok=5000, out_tok=200, cost=0.10)
    _write_agent_json(tmp_path, 1, "generator", in_tok=8000, out_tok=900, cost=0.40)

    s = summarize.summarize(tmp_path)

    # orientation tokens = input tokens of the earliest agent turn (planner, round 0)
    assert s["orientation_tokens"] == 5000
    assert s["total_input_tokens"] == 13000
    assert s["total_output_tokens"] == 1100
    assert abs(s["total_cost_usd"] - 0.50) < 1e-9
    assert s["agent_count"] == 2


def test_summary_handles_empty_dir(tmp_path: Path):
    s = summarize.summarize(tmp_path)
    assert s["agent_count"] == 0
    assert s["orientation_tokens"] is None
