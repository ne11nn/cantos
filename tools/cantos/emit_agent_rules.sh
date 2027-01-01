#!/usr/bin/env bash
# emit_agent_rules.sh — hand Codex the context Claude Code loads for free.
#
# Claude Code auto-loads two things a Codex session otherwise never sees:
#
#   1. .claude/rules/*.md — every rules file, loaded at session start. Codex has
#      no equivalent slot; its .codex/rules/ is execpolicy sandbox policy, an
#      unrelated mechanism. Without this, Codex runs with no communication style,
#      no End Report, no Auto-updates policy, no sub-agent conventions.
#
#   2. The `@path` imports at the foot of CLAUDE.md. Claude Code expands them in
#      place; Codex reads AGENTS.md as plain markdown and leaves the `@` lines as
#      inert text, so context/me.md, context/work.md and the cantos brain file
#      would be missing. Check what Codex really receives with
#      `codex debug prompt-input`, not by asking the model.
#
# Imports are parsed out of CLAUDE.md at run time, so adding or removing one needs
# no edit here. The health check fails when an import does not resolve.
#
# Pair with "additionalContextLimit": 0 in the hook entry, or Codex spills output
# over ~2500 tokens to disk and shows the model a preview instead of the content.
#
# Accessible by: all. Owner: cantos.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
python3 - "$ROOT" <<'PY'
import glob
import json
import os
import re
import sys

root = sys.argv[1]
IMPORT_LINE = re.compile(r"^@(\S+)\s*$")


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read().strip()


blocks, missing = [], []

# 1. The @-imports CLAUDE.md declares, in the order it declares them.
claude_md = os.path.join(root, "CLAUDE.md")
if os.path.isfile(claude_md):
    for line in read(claude_md).splitlines():
        hit = IMPORT_LINE.match(line)
        if not hit:
            continue
        target = os.path.join(root, hit.group(1))
        if not os.path.isfile(target):
            missing.append(hit.group(1))
            continue
        body = read(target)
        if body:
            blocks.append(f"# ===== {hit.group(1)} (imported by CLAUDE.md) =====\n\n{body}")

# 2. Every rules file Claude Code would auto-load.
for p in sorted(glob.glob(os.path.join(root, ".claude", "rules", "*.md"))):
    body = read(p)
    if body:
        rel = os.path.relpath(p, root)
        blocks.append(f"# ===== {rel} (auto-loaded by Claude Code) =====\n\n{body}")

context = "\n\n".join(blocks)
if missing:
    context += ("\n\n# NOTE: CLAUDE.md imports these, but they do not exist: "
                + ", ".join(missing))

print(json.dumps({
    "hookSpecificOutput": {
        "hookEventName": "SessionStart",
        "additionalContext": context,
    }
}))
PY
