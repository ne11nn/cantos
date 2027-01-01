#!/usr/bin/env python3
"""PreToolUse(Bash) guardrail for the Cantos repo.

Blocks the destructive, hard-to-recover git operations that have eaten another
session's work before — without touching the operations pylon and Cantos rely on
every task. Normal `git push`, `git commit`, and soft/mixed `git reset` (recoverable
via reflog) are intentionally allowed. Every pattern also
fires when git carries global options before the subcommand (`-C <dir>`, `-c k=v`,
`--no-pager`), and single-path checkouts and restores — which discard one file's
uncommitted work as quietly as `checkout .` discards all of it — are blocked too.
This is the SECOND layer behind worktree isolation (Pre-Task / Pre-Maintenance
gates): a concurrent session can reset a shared branch and discard your commits.

Reads the hook event JSON (Claude Code or Codex) on stdin. Exit 2 + stderr message = blocked.
Run with `--self-test` to check the pattern table against its known cases.
Uses only the stdlib (python3) — no jq dependency that could silently fail.
"""
import os
import sys
import json
import re

# CMD anchors a match to COMMAND POSITION — start of string, or just after a shell
# separator / `then` / `do`. Without it the patterns also fire on the same text quoted
# inside an argument, so `git commit -m "never git add -A"` was blocked. Documenting a rule must not trip it.
CMD = r"(?:^|[\n;|&(]\s*|\bthen\s+|\bdo\s+|`\s*|\$\(\s*)"

# GIT swallows git's global options, which sit BEFORE the subcommand. pylon's rule is
# to prefix every git command with `-C <worktree>`, so a bare `\bgit\s+` prefix was
# blind exactly where the guard matters most.
GIT = r"\bgit(?:\s+-[cC]\s+\S+|\s+--(?:git-dir|work-tree|namespace)=\S+|\s+--no-pager)*\s+"

# A whole positional word — so a trailing redirection like `2>&1` does not read as a
# second positional argument.
TOKEN = r"[^\s;|&<>#]+(?=[\s;|&]|$)"

# (regex, human reason). `[^\n|&;]*` keeps each match inside a single command
# segment so the dangerous flag must belong to the same git invocation.
PATTERNS = [
    (CMD + GIT + r"push\b[^\n|&;]*(\s--force(-with-lease)?\b|\s-f\b|\s['\"]?\+)",
     "force-push (rewrites remote history)"),
    (CMD + GIT + r"reset\b[^\n|&;]*\s--hard\b",
     "reset --hard (discards commits AND uncommitted working-tree changes)"),
    (CMD + GIT + r"clean\b[^\n|&;]*-[a-zA-Z]*f",
     "clean -f (deletes untracked files — can wipe another session's WIP)"),
    (CMD + GIT + r"branch\b[^\n|&;]*\s-D\b",
     "branch -D (force-deletes a branch, possibly unmerged)"),
    (CMD + GIT + r"checkout\b[^\n|&;]*\s(--\s+)?\.(\s|$)",
     "checkout . (discards ALL uncommitted working-tree changes)"),
    (CMD + GIT + r"restore\b[^\n|&;]*\s(--\s+)?\.(\s|$)",
     "restore . (discards ALL uncommitted working-tree changes)"),
    (CMD + GIT + r"add\b[^\n|&;]*(\s-{1,2}[aAuU]\b|\s--all\b|\s--update\b|\s(--\s+)?\.(\s|$))",
     "git add -A / -u / . (stages OTHER sessions' uncommitted WIP into your commit). "
     "Stage by explicit pathspec instead: git commit <path1> <path2> -m '...'"),
    (CMD + GIT + r"checkout\b[^\n|&;]*\s--\s+\S",
     "checkout -- <path> (discards that path's uncommitted working-tree changes, "
     "another hand's included). To replace a file on purpose use "
     "`git show <ref>:<path> > <path>`"),
    (CMD + GIT + r"checkout(?![^\n|&;]*\s(?:-[bBtp]|--track|--orphan|--detach|--patch)\b)"
     r"(?:\s+-[a-zA-Z]+)*\s+(?!-)" + TOKEN + r"\s+(?!-)" + TOKEN,
     "checkout <tree-ish> <path> (overwrites that path from another revision)"),
    (CMD + GIT + r"restore\b(?![^\n|&;]*(?:\s--staged\b|\s-S\b))[^\n|&;]*\s\S",
     "restore <path> (discards uncommitted working-tree changes; only "
     "`restore --staged` is safe)"),
    (CMD + GIT + r"restore\b[^\n|&;]*(?:\s--worktree\b|\s-W\b)",
     "restore <path> (discards uncommitted working-tree changes; only "
     "`restore --staged` is safe)"),
]


# Same rule as block_secret_reads.py. Change both together.
PLAIN = r"[^\n#'\"`$<>|(){}\\]*"
HEREDOC = re.compile(
    r"^((?:" + PLAIN + r"(?:&&|;)[ \t]*)?"
    r"(?:cat[ \t]+>{1,2}[ \t]*(?!/dev/|/proc/)[\w./~-]+[ \t]+<<[ \t]*(['\"])(\w+)\2"
    r"|cat[ \t]+<<[ \t]*(['\"])(\w+)\4[ \t]*>{1,2}[ \t]*(?!/dev/|/proc/)[\w./~-]+)[ \t]*)\n", re.M)
UNSURE = re.compile(r"<<|['\"`\\#(){}]|\balias\b")


def without_heredoc_data(cmd):
    """Drop a heredoc body only when it is certainly data: `cat` with a quoted delimiter that
    writes to a file. The text before it may hold no quote, comment, group or other heredoc,
    because each of those can make the opener itself data and its body live shell. At the first
    doubt the rest of the command keeps its text and is checked."""
    out, pos = "", 0
    for m in HEREDOC.finditer(cmd):
        if m.start() < pos:
            continue
        end = re.compile(r"^" + (m.group(3) or m.group(5)) + r"$", re.M).search(cmd, m.end())
        if not end or UNSURE.search(cmd[pos:m.start()]):
            break
        out += cmd[pos:m.start()] + m.group(1) + "\n"
        pos = end.end()
    return out + cmd[pos:]


def blocked(cmd, cwd=None):
    """Return the human reason this command is refused, or None."""
    cmd = without_heredoc_data(cmd)
    for pat, why in PATTERNS:
        if re.search(pat, cmd) and not (why.startswith("branch -D") and _all_merged(cmd, cwd)):
            return why
    return None


# `branch -D` is allowed when git itself proves that nothing would be lost: every commit of each
# named branch is on origin/main or has a patch-equivalent there (a squash or rebase landing). A
# merge commit has no patch-equivalent, so it blocks. The command must be the delete and nothing
# else, because an earlier part of a longer one could move the branch after the proof.
DELETE_ONLY = re.compile(
    r"(?:cd ([\w./-]+) && )?git(?: -C ([\w./-]+))? branch -D((?: [A-Za-z0-9_][\w./-]*)+)"
    r"(?: 2>&1)?(?: \| (?:tail|head) -n? ?\d+)?")


def _all_merged(cmd, cwd):
    import subprocess
    m = DELETE_ONLY.fullmatch(cmd.strip())
    if not m or not cwd:
        return False
    repo = os.path.join(cwd, m.group(1) or "", m.group(2) or "")
    for name in m.group(3).split():
        try:
            unique = subprocess.run(
                ["git", "-C", repo, "rev-list", "--right-only", "--cherry-pick", "--max-count=1",
                 "refs/remotes/origin/main...refs/heads/" + name, "--"],
                capture_output=True, text=True, timeout=20)
        except Exception:
            return False
        if unique.returncode or unique.stdout.strip():
            return False
    return True


MUST_BLOCK = [
    "git checkout -- app/globals.css",
    "git -C /repo/wt checkout -- app/globals.css",
    "git checkout HEAD -- a b",
    "git checkout main -- .github/workflows/x.yml",
    "git checkout -q HEAD -- file",
    "git checkout main app/globals.css",
    "git checkout -- .",
    "git restore app/globals.css",
    "git restore --source=HEAD~1 app/x.css",
    "git restore --staged --worktree app/x.css",
    "git -C wt restore .",
    "git -C wt reset --hard HEAD~1",
    "git -C wt add -A",
    "git -c core.pager=cat add .",
    "git -C wt push --force origin x",
    "git push origin +main",
    "git push origin '+HEAD:main'",
    "git push origin +:",
    "git --no-pager branch -D feat",
    "cd wt && git checkout -- file",
    "bash <<'E'\ngit reset --hard\nE",
    "cd /w && bash <<'E'\ngit reset --hard\nE",
    "cat <<'E' | bash\ngit reset --hard\nE",
    "git branch -D $B",
    "cat <<E\n$(git reset --hard)\nE",
    "\"bash\" <<'E'\ngit reset --hard\nE",
    "cat <<'E' | \"$SHELL\"\ngit reset --hard\nE",
    "# <<E\ngit reset --hard\nE",
    "# cat > f <<'E'\ngit reset --hard\nE",
    "echo \"\ncat > f <<'E'\n\"\ngit reset --hard\nE",
    "cat > f <<'E'\nx\nE\ngit reset --hard",
    "cat > f <<\"E\" && git reset --hard\nx\nE",
    ": <<'A'\ncat > f <<'true'\nA\ngit reset --hard\ntrue",
    "echo '\"' \"\ncat > f <<'E'\n$(git reset --hard)\nE\n\"",
    "cat() { bash; }; cat > f <<'E'\ngit reset --hard\nE",
    "cat > /dev/stdout <<'E' \ngit reset --hard\nE",
    "python3 - <<'PY'\nimport os\nos.system(\"\"\"\ngit reset --hard\n\"\"\")\nPY",
]

MUST_ALLOW = [
    "git checkout main",
    "git -C wt checkout worktree-audit-fixes",
    "git checkout -b feat main",
    "git checkout -q -b feat main",
    "git checkout --track origin/feat",
    "git checkout --detach ab35baab",
    "git checkout main 2>&1 | tail -3",
    "git checkout main; git log --oneline -1",
    "git restore --staged foo bar",
    'git commit -m "never git checkout -- x"',
    "git show main:tsconfig.json > tsconfig.json",
    "git switch main",
    "git -C wt status -sb",
    "git diff --stat main HEAD -- .github/workflows/ci.yml",
    "git log --oneline main..HEAD -- .github",
    "git commit --amend --no-edit -- .github/workflows/ci.yml",
    "git cherry-pick ab35baab..ecd33afd",
    "git update-ref -d refs/heads/x",
    "git push -u origin worktree-audit-fixes",
    "git push origin HEAD:main 2>&1 | tail -3",
    "git reset --soft HEAD~1",
    "cat > n.md <<'E'\ngit checkout -- x\nE",
    "cd /w && cat > n.md <<'E'\ngit checkout -- x\nE\ngit status",
    "mkdir -p d\ncat > d/a <<'E'\ngit add -A\nE\ncat > d/b <<'E'\ngit add -A\nE\nls d",
]


def self_test():
    failures = 0
    for cmd in MUST_BLOCK:
        why = blocked(cmd)
        print(("ok   BLOCK  " if why else "FAIL BLOCK  ") + cmd)
        failures += 0 if why else 1
    for cmd in MUST_ALLOW:
        why = blocked(cmd)
        print(("FAIL ALLOW  " if why else "ok   ALLOW  ") + cmd
              + (("  <- " + why) if why else ""))
        failures += 1 if why else 0
    if failures:
        print("FAILED %d of %d cases" % (failures, len(MUST_BLOCK) + len(MUST_ALLOW)))
        return 1
    print("PASS %d cases" % (len(MUST_BLOCK) + len(MUST_ALLOW)))
    return 0


if sys.argv[1:] == ["--self-test"]:
    sys.exit(self_test())

try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)  # Unrecognized payload — never block on parse failure.

# The payload shape differs per harness: Claude Code sends
# {"tool_input": {"command": "..."}}, while Codex's `exec` tool sends the shell
# command buried elsewhere (its rollout logs show the model emitting
# `tools.exec_command({"cmd": "...", "workdir": "..."})`). Rather than enumerate
# shapes, collect EVERY string under tool_input and test each one — a guard that
# silently matches nothing is worse than one that occasionally matches a
# description field, and CMD (above) already keeps quoted mentions from firing.
def _strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from _strings(v)
    elif isinstance(node, list):
        for v in node:
            yield from _strings(v)


if not isinstance(data, dict):
    sys.exit(0)

candidates = [s for s in _strings(data.get("tool_input")) if s.strip()]
candidates += [data[k] for k in ("command", "cmd")
               if isinstance(data.get(k), str) and data[k].strip()]

# Codex's `exec` tool does not hand over a bare command: its rollout logs show the
# tool call arriving as a JS snippet, `tools.exec_command({"cmd":"git status", ...})`.
# Pull the quoted value back out so the real command reaches the patterns below —
# without it the guard sees only the wrapper, where nothing sits at command position.
EMBEDDED = re.compile(r'["\']?\b(?:cmd|command|script)["\']?\s*:\s*("(?:[^"\\]|\\.)*")')
for text in list(candidates):
    for m in EMBEDDED.finditer(text):
        try:
            candidates.append(json.loads(m.group(1)))
        except Exception:
            pass

if not candidates:
    sys.stderr.write("dangerous-git guard: unrecognised payload shape ("
                     + ", ".join(sorted(data)) + ")\n")
    sys.exit(0)

# ── Commit scope: committing a SHARED file you have not looked at ───────────
# `git commit <path>` commits that path's whole working-tree content, other
# sessions' uncommitted hunks included. A written rule to diff first does not hold
# under pressure, so this makes the evidence unavoidable: the FIRST commit
# naming a big pending change to a shared file is refused and the diff printed.
# Re-run it and it passes — the point is that the headings reach the transcript
# before the commit does, not that the commit is forbidden.
SHARED = re.compile(
    r"^(?:decisions/log\.md|registry/index\.md|CLAUDE\.md"
    r"|references/[^/]+\.md|\.assistants/[^/]+/[^/]+\.md"
    r"|projects/[^/]+/context\.md)$")
SCOPE_STATE = ".claude/session-state/commit-scope.state"
BIG = 50  # added+removed lines that make "I read it" not credible without looking


def _commit_paths(cmd):
    """Pathspecs of a real `git commit <path>`, or [] when it is not that shape.

    Segment-anchored on purpose. Reusing CMD here matched the same text quoted
    INSIDE an argument — the very false positive CMD exists to stop for the
    destructive patterns — so a self-test harness that merely
    printed a commit command tripped the guard. Split on shell separators and
    require the segment to START with git, which cannot match inside a quote.
    """
    for seg in re.split(r"[\n;|&]+", cmd):
        seg = seg.strip()
        m = re.match(r"git(?:\s+-[cC]\s+\S+|\s+--no-pager)*\s+commit\b(.*)$", seg)
        if not m:
            continue
        # Drop quoted spans first: a commit MESSAGE naming a path is not a
        # pathspec, and a multi-word -m value outruns a one-token skip.
        # Fail-open by design — a genuinely quoted path just means no warning.
        rest = re.sub(r"'[^']*'|\"[^\"]*\"", " ", m.group(1))
        out, skip = [], False
        for tok in rest.split():
            if skip:
                skip = False
                continue
            if tok in ("-m", "-F", "--message", "--file", "--author", "--date"):
                skip = True
                continue
            if tok.startswith("-"):
                continue
            out.append(tok.strip("'\""))
        if out:
            return out
    return []


def unlooked_shared(cmd, sid="global"):
    import subprocess, os
    root = os.environ.get("CLAUDE_PROJECT_DIR") or "."
    paths = [p for p in _commit_paths(cmd) if SHARED.match(p)]
    if not paths:
        return None
    state = os.path.join(root, SCOPE_STATE)
    try:
        seen = set(open(state).read().split())
    except OSError:
        seen = set()
    for path in paths:
        if sid + ":" + path in seen:
            continue
        try:
            stat = subprocess.run(["git", "diff", "HEAD", "--numstat", "--", path],
                                  cwd=root, capture_output=True, text=True, timeout=10).stdout.split()
            added, removed = int(stat[0]), int(stat[1])
            diff = subprocess.run(["git", "diff", "HEAD", "--", path],
                                  cwd=root, capture_output=True, text=True, timeout=10).stdout
        except Exception:
            continue
        heads = [l[1:].strip() for l in diff.splitlines() if re.match(r"^\+#{1,3} ", l)]
        if added + removed < BIG and len(heads) < 2:
            continue
        try:
            os.makedirs(os.path.dirname(state), exist_ok=True)
            with open(state, "a") as fh:
                fh.write(sid + ":" + path + "\n")
        except OSError:
            pass
        return (path, added, removed, heads)
    return None


for cmd in candidates:
    hit = unlooked_shared(cmd, str(data.get("session_id") or os.environ.get("CODEX_THREAD_ID") or "global"))
    if hit:
        path, added, removed, heads = hit
        sys.stderr.write(
            "BLOCKED ONCE: " + path + " is a SHARED file with +" + str(added) + "/-" + str(removed)
            + " pending lines, and this session has not looked at that diff.\n"
            + ("Headings it would add:\n  " + "\n  ".join(heads[:12]) + "\n" if heads else "")
            + "Sessions can run in parallel, so some of this may be another session's "
              "uncommitted work, which `git commit <path>` would land under YOUR message "
              "Run `git diff HEAD -- " + path + "`, confirm every "
              "hunk is yours, and drop the file from the pathspec if it is not. "
              "Re-running the same commit now passes.\n"
        )
        sys.exit(2)

for cmd in candidates:
    # The directory this command runs in, or None when the payload does not show it.
    inp = data.get("tool_input") if isinstance(data.get("tool_input"), dict) else data
    cwd = None
    if cmd in (inp.get("command"), inp.get("cmd")):
        cwd = os.path.join(data.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd(),
                           inp.get("workdir") or "")
    why = blocked(cmd, cwd)
    if why:
        sys.stderr.write(
            "BLOCKED: this command matches a destructive git pattern — " + why + ".\n"
            "Command: " + cmd + "\n"
            "Sessions can run in parallel, and a destructive git op on a shared branch can "
            "wipe another session's commits, so you do not have "
            "authority to run this. Use worktree isolation instead. If it is genuinely "
            "required, ask the user to run it. `branch -D <name>` passes as a "
            "command of its own once every commit is on origin/main or has an equivalent there.\n"
        )
        sys.exit(2)

sys.exit(0)
