#!/usr/bin/env bash
# COMPONENT 5 (Lifecycle) — bootstrap.sh: ONE-TIME per-project setup.
#
# Scaffolds the EMPTY state files + repo skeleton + git init into a TARGET repo, then
# stops. It does NOT populate them — the agents do. Idempotent: re-running never
# clobbers existing agent-owned state (the guard is "create only if absent").
#
# Usage: bootstrap.sh <target-dir>
set -euo pipefail

HARNESS_DIR="$(cd "$(dirname "$0")" && pwd)"
TARGET="${1:?usage: bootstrap.sh <target-dir>}"
mkdir -p "$TARGET"
TARGET="$(cd "$TARGET" && pwd)"

# git init (checkpoint substrate) if the target is not yet a repo
if [ ! -d "$TARGET/.git" ]; then
    git -C "$TARGET" init -q
    echo "[bootstrap] git init $TARGET"
fi

# agent prompts: always refreshed from the harness (Human-owned templates)
mkdir -p "$TARGET/agents"
if compgen -G "$HARNESS_DIR/agents/*.md" >/dev/null; then
    cp "$HARNESS_DIR/agents/"*.md "$TARGET/agents/"
fi

# stamp_if_absent <template-relative-path> <dest-relative-path> [chmod]
stamp_if_absent() {
    local src="$HARNESS_DIR/$1" dest="$TARGET/$2"
    if [ -f "$dest" ]; then
        echo "[bootstrap] keep existing $2"
    else
        cp "$src" "$dest"
        [ "${3:-}" = "+x" ] && chmod +x "$dest"
        echo "[bootstrap] stamped $2"
    fi
}

# Human-owned config + mechanical gate: stamp only if absent
stamp_if_absent templates/CLAUDE.md CLAUDE.md
stamp_if_absent templates/init.sh   init.sh +x

# Empty state files (Planner/Generator populate later): create only if absent
stamp_if_absent templates/feature_list.json feature_list.json
stamp_if_absent templates/progress.md       progress.md
stamp_if_absent templates/spec.md           spec.md

# sprint-contract.md and feedback.md are authored by the Evaluator at runtime —
# intentionally NOT stamped here.

echo "[bootstrap] target ready: $TARGET"
