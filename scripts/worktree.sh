#!/usr/bin/env bash
# Create (or attach) a per-component git worktree on its own branch, in a
# sibling directory: ../harness-worktrees/<name>  on branch  component/<name>.
#
# This is the development discipline for the build: each component is developed
# in isolation on its own branch/worktree, then merged back to the integration
# branch. See plan/00-overview.md.
#
# Usage: scripts/worktree.sh <component-name>
#        scripts/worktree.sh --list
#        scripts/worktree.sh --remove <component-name>
set -euo pipefail

repo_root="$(git rev-parse --show-toplevel)"
wt_base="$(dirname "$repo_root")/harness-worktrees"

cmd="${1:?usage: worktree.sh <component-name> | --list | --remove <name>}"

case "$cmd" in
    --list)
        git worktree list
        ;;
    --remove)
        name="${2:?usage: worktree.sh --remove <name>}"
        git worktree remove --force "$wt_base/$name"
        echo "removed worktree $wt_base/$name (branch component/$name kept)"
        ;;
    *)
        name="$cmd"
        branch="component/$name"
        wt_dir="$wt_base/$name"
        mkdir -p "$wt_base"
        if [ -d "$wt_dir" ]; then
            echo "worktree already exists: $wt_dir" >&2
        elif git show-ref --quiet "refs/heads/$branch"; then
            git worktree add "$wt_dir" "$branch"
        else
            git worktree add -b "$branch" "$wt_dir"
        fi
        echo "$wt_dir"
        ;;
esac
