#!/usr/bin/env bash
# COMPONENT 3 (Verification) — init.sh: the MECHANICAL PROOF gate.
#
# Idempotent, deterministic, target-agnostic entry point. It:
#   1. sets up / verifies the environment (deps) via the project runner (uv);
#   2. runs the linters (quality gate);
#   3. runs the FULL test suite.
# It exits NON-ZERO on the first failure, so the loop cannot mark a feature
# `passes: true` without green tests (counters F4). It is also run on every resume
# so no one builds on a broken base (counters F2).
#
# Stamped into a target by bootstrap.sh; the human may edit the stack specifics.
set -euo pipefail
cd "$(dirname "$0")"

echo "[init.sh] === mechanical proof gate ==="

# 1. environment / dependencies
if command -v uv >/dev/null 2>&1; then
    echo "[init.sh] uv sync"
    uv sync
    RUN="uv run"
else
    echo "[init.sh] WARNING: uv not found; using system tools" >&2
    RUN=""
fi

# 2. lint (quality gate) — only if ruff is available in the env
if $RUN ruff --version >/dev/null 2>&1; then
    echo "[init.sh] ruff check ."
    $RUN ruff check .
else
    echo "[init.sh] ruff not available — skipping lint"
fi

# 3. tests (the hard gate)
echo "[init.sh] pytest"
$RUN pytest

echo "[init.sh] === GREEN ==="
