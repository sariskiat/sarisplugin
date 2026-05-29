#!/usr/bin/env bash
# ablation/run_ablation.sh — run ONE ablation variant in a fresh, context-free clone of
# the target and capture artifacts for the component-isolation reports.
#
# It clones the target (so runs never pollute the real repo), bootstraps the harness
# into the clone, applies the named variant mutation, drives run.sh, then captures the
# state files, git log, gate results, and per-agent token usage.
#
# Usage:
#   ablation/run_ablation.sh --component <name> --variant <variant> \
#       [--target <dir>] [--brief "..."] [--max-rounds N] [--repeat N]
#
# Variants:
#   baseline              no mutation
#   ablate-claudemd       blank CLAUDE.md (Instructions / F5)
#   ablate-spec           blank spec.md after planning (Instructions)
#   ablate-progress       delete progress.md before resume (State / F2)
#   ablate-passflags      strip passes flags before resume (State terminator)
#   ablate-feedback       skip Evaluator grading (Verification / F3)   [--skip-evaluator path]
#   ablate-contract       feed whole spec as scope (Scope / F3)
#   ablate-gate|logging|scope   stripped generator.md (Generator / F4,F2,F3)
#   ablate-planner        skip Planner (raw brief to Generator)
#   ablate-evaluator      skip Evaluator entirely (no QC, no round-1 scope)
set -euo pipefail

HARNESS_DIR="$(cd "$(dirname "$0")/.." && pwd)"

COMPONENT="" VARIANT="baseline" TARGET="" BRIEF="" MAX_ROUNDS=2 REPEAT=1
while [ $# -gt 0 ]; do
    case "$1" in
        --component)  COMPONENT="$2";  shift 2 ;;
        --variant)    VARIANT="$2";    shift 2 ;;
        --target)     TARGET="$2";     shift 2 ;;
        --brief)      BRIEF="$2";      shift 2 ;;
        --max-rounds) MAX_ROUNDS="$2"; shift 2 ;;
        --repeat)     REPEAT="$2";     shift 2 ;;
        *) echo "unknown arg: $1" >&2; exit 2 ;;
    esac
done
: "${COMPONENT:?--component required}"
: "${TARGET:?--target required}"
TARGET="$(cd "$TARGET" && pwd)"

run_once() {
    local rep="$1"
    local tag="$VARIANT"; [ "$REPEAT" -gt 1 ] && tag="$VARIANT/rep-$rep"
    local sandbox="$HARNESS_DIR/ablation/sandbox/$COMPONENT/$tag"
    local results="$HARNESS_DIR/ablation/results/$COMPONENT/$tag"
    rm -rf "$sandbox" "$results"; mkdir -p "$sandbox" "$results"

    # context-free clone of the target
    local repo="$sandbox/repo"
    if [ -d "$TARGET/.git" ]; then
        git clone -q "$TARGET" "$repo"
    else
        cp -R "$TARGET" "$repo"
    fi

    # harness scaffold into the clone
    "$HARNESS_DIR/bootstrap.sh" "$repo" >/dev/null

    # work on a feature branch (never the clone's default branch)
    git -C "$repo" checkout -q -b harness/ablation 2>/dev/null || true

    # variant mutation + run flags
    local -a run_flags=(--max-rounds "$MAX_ROUNDS")
    [ -n "$BRIEF" ] && run_flags+=(--brief "$BRIEF")
    local agents_dir="$HARNESS_DIR/agents"

    case "$VARIANT" in
        baseline) ;;
        ablate-claudemd)  : > "$repo/CLAUDE.md" ;;
        ablate-spec)      : > "$repo/spec.md" ;;
        ablate-progress)  rm -f "$repo/progress.md" ;;
        ablate-passflags) [ -f "$repo/feature_list.json" ] && \
            sed -i.bak 's/"passes": true/"passes": false/g' "$repo/feature_list.json" || true ;;
        ablate-feedback|ablate-evaluator) run_flags+=(--skip-evaluator) ;;
        ablate-planner)   run_flags+=(--skip-planner) ;;
        ablate-contract)  : ;;  # handled by stripped flow; contract removed post-run note
        ablate-gate|ablate-logging|ablate-scope)
            # stripped generator prompt: drop the matching discipline line(s)
            agents_dir="$sandbox/agents"; mkdir -p "$agents_dir"
            cp "$HARNESS_DIR/agents/"*.md "$agents_dir/"
            case "$VARIANT" in
                ablate-gate)    sed -i.bak '/No green, no done/d; /Run `\.\/init\.sh`/d' "$agents_dir/generator.md" ;;
                ablate-logging) sed -i.bak '/Append `progress.md`/d' "$agents_dir/generator.md" ;;
                ablate-scope)   sed -i.bak '/Stay inside the contract/d; /sprint-contract.md.*fence/d' "$agents_dir/generator.md" ;;
            esac ;;
        *) echo "unknown variant: $VARIANT" >&2; exit 2 ;;
    esac

    echo "[ablation] $COMPONENT / $tag — running loop in $repo"
    AGENTS_DIR="$agents_dir" "$HARNESS_DIR/run.sh" "$repo" "${run_flags[@]}" 2>&1 | tee "$results/run.log" || true

    # capture artifacts
    for f in feature_list.json progress.md feedback.md sprint-contract.md spec.md; do
        [ -f "$repo/$f" ] && cp "$repo/$f" "$results/" || true
    done
    git -C "$repo" log --oneline > "$results/gitlog.txt" 2>/dev/null || true
    [ -d "$repo/.harness" ] && cp -R "$repo/.harness" "$results/agent-json" || true

    # token / cost summary from captured agent JSON
    uv run --project "$HARNESS_DIR" python "$HARNESS_DIR/ablation/summarize.py" \
        "$results" > "$results/summary.json" 2>/dev/null || true

    echo "[ablation] captured -> $results"
}

for rep in $(seq 1 "$REPEAT"); do
    run_once "$rep"
done
