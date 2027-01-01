#!/bin/bash
# Cantos repo cleanup — retires merged worktrees and branch refs, reclaims disk.
#
# Safety contract: nothing is deleted unless its content provably survives
# elsewhere — reachable from an origin ref, or copied into ARCHIVE below.
# Every "is it safe" question is answered by CONTAINMENT (is this commit
# reachable from origin?), never by EXISTENCE (does a ref with this name exist?).
#
# Usage: tools/cantos/git_cleanup.sh [--dry-run]
#   --dry-run  print every mutation without performing it. Run this first.

set -u
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TS="$(date +%Y%m%d-%H%M%S)"
ARCHIVE="$HOME/.cantos-archive/git-cleanup-$TS"
DRY=0
[ "${1:-}" = "--dry-run" ] && DRY=1

cd "$REPO" || exit 1
say() { echo "[$(date +%H:%M:%S)] $*"; }
run() { if [ $DRY -eq 1 ]; then echo "    DRY: $*"; else eval "$@"; fi; }

say "=== cantos git cleanup ($([ $DRY -eq 1 ] && echo DRY-RUN || echo LIVE)) ==="
say "before: $(du -sh .git 2>/dev/null | cut -f1) .git / $(du -sh .claude/worktrees 2>/dev/null | cut -f1) worktrees"
mkdir -p "$ARCHIVE"
git fetch origin --quiet 2>/dev/null

# ---------------------------------------------------------------- PHASE 1
# Push any commit that exists on NO origin ref. A branch whose same-named
# remote counterpart merely lags is NOT at risk if main already contains it,
# and a branch that has diverged cannot be fast-forwarded — it gets a new
# preserve/ ref instead, which is additive and disturbs no other session.
say ""
say "PHASE 1 - preserve every commit that exists on no origin ref"
for b in $(git for-each-ref --format='%(refname:short)' refs/heads/); do
  n=$(git rev-list --count "$b" --not --remotes=origin 2>/dev/null || echo 0)
  [ "$n" = "0" ] && continue
  if git show-ref --verify -q "refs/remotes/origin/$b" \
     && git merge-base --is-ancestor "origin/$b" "$b" 2>/dev/null; then
    say "  $b: $n commit(s) at risk, fast-forward -> push"
    run "git push origin '$b'"
  else
    say "  $b: $n commit(s) at risk, diverged/new -> preserve ref"
    run "git push origin '$b:refs/heads/preserve/$b-$TS'"
  fi
done
say "  (nothing listed above = every local commit is already on origin)"

# ---------------------------------------------------------------- PHASE 2
# Retire worktrees whose branch is fully merged into main.
# Skipped: dirty, locked, or touched in the last 2h (a live session may own it).
say ""
say "PHASE 2 - retire merged worktrees"
MERGED=$(git branch --merged main --format='%(refname:short)' | grep -v '^main$')
LOCKED=$(git worktree list --porcelain | grep -B3 '^locked' | grep '^worktree ' | sed 's|^worktree ||')
for wt in "$REPO"/.claude/worktrees/*/; do
  wt="${wt%/}"; name=$(basename "$wt")
  br=$(git -C "$wt" rev-parse --abbrev-ref HEAD 2>/dev/null)
  [ -z "$br" ] && { say "  SKIP $name - not a git worktree"; continue; }
  echo "$MERGED" | grep -qx "$br" || { say "  KEEP $name ($br) - not merged into main"; continue; }
  echo "$LOCKED" | grep -qxF "$wt" && { say "  KEEP $name - locked"; continue; }
  [ -n "$(git -C "$wt" status --porcelain)" ] && { say "  KEEP $name - uncommitted work"; continue; }
  [ -n "$(find "$wt" -maxdepth 2 -newermt '-2 hours' -not -path '*/node_modules/*' -print -quit 2>/dev/null)" ] \
    && { say "  KEEP $name - touched <2h ago, may be in use"; continue; }

  # Archive ignored-but-possibly-precious files (.env, configs, small media).
  # Build junk is skipped; so is anything >50MB, which is reported so a large
  # ignored artifact is never silently destroyed.
  dest="$ARCHIVE/$name"; n=0
  while IFS= read -r p; do
    case "$p" in */node_modules/*|*/.next/*|*/dist/*|*/build/*|*/.venv/*|*/__pycache__/*|*/.turbo/*|*/target/*) continue;; esac
    [ -f "$wt/$p" ] || continue
    sz=$(wc -c < "$wt/$p" 2>/dev/null | tr -d " " || echo 0)
    if [ "$sz" -gt 52428800 ]; then say "    OVERSIZE (not archived, will be lost): $p ($((sz/1048576))MB)"; continue; fi
    [ $DRY -eq 0 ] && { mkdir -p "$dest/$(dirname "$p")"; cp -p "$wt/$p" "$dest/$p" 2>/dev/null; }
    n=$((n+1))
  done < <(git -C "$wt" status --porcelain --ignored=matching | sed -n 's/^!! //p')

  say "  RETIRE $name ($br) - merged into main; archived $n ignored file(s)"
  run "git worktree remove --force '$wt'"
done

# ---------------------------------------------------------------- PHASE 3
# Delete merged branch refs with no worktree. `git branch -d` refuses a branch
# that is not merged into its OWN remote counterpart even when main contains it
# — that refusal is left standing on purpose. Force-deleting is a human call.
say ""
say "PHASE 3 - delete merged branch refs (content lives in main)"
for br in $MERGED; do
  git worktree list --porcelain | grep -q "^branch refs/heads/$br$" && { say "  KEEP $br - has a worktree"; continue; }
  say "  DELETE $br"
  run "git branch -d '$br'"
done
say "  (stash-archive-* and preserve/* are archives - never force-deleted here)"

# ---------------------------------------------------------------- PHASE 4
say ""
say "PHASE 4 - prune and repack"
run "git worktree prune -v"
run "git remote prune origin"
run "git reflog expire --expire=90.days --expire-unreachable=30.days --all"
run "git gc --prune=30.days.ago"

say ""
say "after: $(du -sh .git 2>/dev/null | cut -f1) .git / $(du -sh .claude/worktrees 2>/dev/null | cut -f1) worktrees"
say "archive (plaintext env copies may be here - owner-only): $ARCHIVE"
[ $DRY -eq 0 ] && chmod -R go-rwx "$ARCHIVE" 2>/dev/null
say "=== done ==="
