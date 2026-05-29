#!/usr/bin/env bash
# COMPONENT 5 (Lifecycle) — run.sh: the SINGLE orchestration command.
#
# Drives the exact flowchart sequence; agents never talk directly — this script only
# shuttles control, and files are the only bridge:
#
#   0. bootstrap.sh (if target not set up)
#   1. Planner            — once/project: write spec.md, init feature_list.json
#   2. Evaluator (round 1)— scope only, no code: write first sprint-contract.md
#   3. ROUND LOOP until feature_list.json all passes:true (or --max-rounds):
#        Generator  — build contracted features (TDD) -> ./init.sh -> commit -> flip passes -> append progress.md
#        GATE       — run ./init.sh independently; a red gate aborts the round (F4 defence-in-depth)
#        Evaluator  — grade -> feedback.md + next sprint-contract.md
#   4. all-done? -> PROJECT END ; else next round
#
# Usage: run.sh <target-dir> [--max-rounds N] [--brief "..."] [--dry-run]
# Env:   AGENT_TIMEOUT (seconds per agent call, default 1800)
set -euo pipefail

HARNESS_DIR="$(cd "$(dirname "$0")" && pwd)"
TARGET="${1:?usage: run.sh <target-dir> [--max-rounds N] [--brief ...] [--dry-run]}"
shift || true

MAX_ROUNDS=10
BRIEF=""
DRY_RUN=0
AGENT_TIMEOUT="${AGENT_TIMEOUT:-1800}"
while [ $# -gt 0 ]; do
    case "$1" in
        --max-rounds) MAX_ROUNDS="$2"; shift 2 ;;
        --brief)      BRIEF="$2";      shift 2 ;;
        --dry-run)    DRY_RUN=1;       shift ;;
        *) echo "unknown arg: $1" >&2; exit 2 ;;
    esac
done

mkdir -p "$TARGET"
TARGET="$(cd "$TARGET" && pwd)"
CLI=(uv run --project "$HARNESS_DIR" python -m harness_lib.cli)
FEATURES="$TARGET/feature_list.json"

log() { echo "[run] $*"; }

# Drive one agent as a headless claude -p run seeded with its prompt, scoped to TARGET.
# Output JSON is archived under $TARGET/.harness for audit / ablation capture.
run_agent() {
    local role="$1" prompt_file="$2" task="$3"
    local round="${4:-0}"
    local outdir="$TARGET/.harness/round-${round}"
    mkdir -p "$outdir"
    log "AGENT $role (round $round)"
    if [ "$DRY_RUN" = "1" ]; then
        echo "DRYRUN AGENT=$role ROUND=$round"
        return 0
    fi
    ( cd "$TARGET" && "$HARNESS_DIR/scripts/timeout.sh" "$AGENT_TIMEOUT" \
        claude -p "$task" \
            --append-system-prompt "$(cat "$HARNESS_DIR/agents/$prompt_file")" \
            --permission-mode acceptEdits \
            --output-format json ) | tee "$outdir/${role}.json" >/dev/null
}

gate() {
    local round="$1"
    log "GATE ./init.sh (round $round)"
    if [ "$DRY_RUN" = "1" ]; then
        echo "DRYRUN GATE ROUND=$round"
        return 0
    fi
    ( cd "$TARGET" && ./init.sh )
}

all_done() {
    [ "$DRY_RUN" = "1" ] && return 1   # nothing flips in dry-run; loop runs to max-rounds
    "${CLI[@]}" all-done "$FEATURES"
}

# --- 0. bootstrap if needed -------------------------------------------------
if [ ! -f "$TARGET/CLAUDE.md" ] || [ ! -f "$FEATURES" ]; then
    log "bootstrap"
    [ "$DRY_RUN" = "1" ] && echo "DRYRUN BOOTSTRAP" || "$HARNESS_DIR/bootstrap.sh" "$TARGET"
fi

# --- 1. Planner (once) ------------------------------------------------------
run_agent planner planner.md \
    "Read CLAUDE.md and the target repo. Find the gaps between the brief and the current
     code. Write spec.md (observable behaviours) and initialise feature_list.json 1:1.
     Brief: ${BRIEF:-<see CLAUDE.md / repo docs>}. Stop after one pass." 0

# --- 2. Evaluator round 1 (scope only, no code) -----------------------------
run_agent evaluator evaluator.md \
    "ROUND 1, SCOPE ONLY (no code exists yet). Read spec.md + feature_list.json and write
     the first sprint-contract.md to bound round 1. Do NOT grade code; do NOT write feedback.md." 1

# --- 3. round loop ----------------------------------------------------------
round=1
while [ "$round" -le "$MAX_ROUNDS" ]; do
    if all_done; then
        log "feature_list.json all passes:true"
        break
    fi
    log "=== ROUND $round ==="

    run_agent generator generator.md \
        "ROUND $round. Build ONLY the features named in sprint-contract.md, in order, TDD
         (failing test first). After each: run ./init.sh, git commit (only if green,
         message refs F-NNN), flip its passes:true in feature_list.json, append progress.md." "$round"

    gate "$round"

    run_agent evaluator evaluator.md \
        "END OF ROUND $round. Read the code + spec.md + feature_list.json. Write feedback.md
         (rubric: spec fidelity, test adequacy, regressions, shallowness) and the NEXT
         sprint-contract.md, carrying forward every flagged item." "$round"

    round=$((round + 1))
done

# --- 4. terminator ----------------------------------------------------------
if all_done; then
    log "PROJECT END — all features pass"
    exit 0
elif [ "$DRY_RUN" = "1" ]; then
    log "PROJECT END (dry-run sequence complete)"
    exit 0
else
    log "stopped after $MAX_ROUNDS rounds without all-done (see feature_list.json)"
    exit 1
fi
