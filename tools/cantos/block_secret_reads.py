#!/usr/bin/env python3
"""PreToolUse(Bash) guardrail: never let the shell DISPLAY a secrets file.

An agent that runs `cat .env` or a plain `grep` over it copies live credentials
into its own transcript. A transcript is not a secure store, so the bytes count as
leaked the moment they are rendered. The health check catches secrets that are
TRACKED; this hook catches secrets that are about to be PRINTED.

The rule is about the SHELL rendering bytes, not about reading a secret at all:
a python script file or a heredoc script that parses `.env` and prints a length,
a boolean, or a rotated value is the sanctioned path and stays allowed. So is
`grep -c/-q/-l/-L`, which answers "is the key there" without echoing the value.

Reads the hook event JSON (Claude Code or Codex) on stdin. Exit 2 + stderr message = blocked.
Run with `--self-test` to check the pattern table against its known cases.
Uses only the stdlib (python3) — no jq dependency that could silently fail.
"""
import sys
import json
import re

# --- What counts as a secrets file -----------------------------------------
# `.env.example` and its kin are templates. Other `.age` files are ciphertext, so
# only decrypting one to the screen counts (AGE_STDOUT below).
SECRET_PATTERNS = [
    r"accounts\.local\.md",
    r"(?:^|[^A-Za-z0-9_\\-])\.env(?!\.(?:example|sample|template)\b)(?:\.[A-Za-z0-9_.-]+)?(?:$|[^A-Za-z0-9_.-])",
    r"identity\.txt",
]
SECRET = re.compile("|".join(SECRET_PATTERNS), re.IGNORECASE)

# --- What counts as displaying it ------------------------------------------
# Word-anchored so `-o /tmp/x` is not read as `od` and `concat` is not `cat`.
VERBS = re.compile(
    r"\b(?:cat|head|tail|less|more|sed|awk|xxd|hexdump|od|strings|bat|nl|cut"
    r"|paste|rev|tac|base64)\b"
    r"|\bpython3?\s+-c\b"
    r"|\bnode\s+-e\b"
)

# grep is a display verb UNLESS it is restricted to counting/quiet/names-only.
GREP = re.compile(r"\bgrep\b")
GREP_SAFE = re.compile(r"\bgrep\b.*\s-[A-Za-z]*[cqlL][A-Za-z]*\b", re.S)
# `grep -o '^NAME'` on an .env file, when the pattern can match nothing but the characters of a
# key name. No other option may follow, because a second `-e` pattern could print the value.
GREP_NAMES = re.compile(
    r"\bgrep\s+(?:-[A-Za-z]+\s+)*-[A-Za-z]*o[A-Za-z]*\s+(?:-E\s+)?(['\"])\^"
    r"(?:\([A-Za-z0-9_|]*\)|[A-Za-z0-9_]|\[(?:A-Z|a-z|0-9|_)+\][*+]?)*=?\1(?!.*\s-)"
    r"(?!.*(?:identity|accounts\.local))", re.S)

# --- Which part of the command does the reading ------------------------------
# The reader and the secret must sit in the SAME shell segment. Matching them
# anywhere in the command would refuse `ls .env* | head` and any long command that
# merely names a secret.
SEGMENT = re.compile(r"(?:'[^']*'|\"(?:\\.|[^\"\\])*\"|\\.|[<>]&|&>|>\||[^;|&\n'\"\\]|['\"\\])+", re.S)
QUOTED = re.compile(r"'[^']*'|\"(?:\\.|[^\"\\])*\"", re.S)
# Same rule as block_dangerous_git.py. Change both together.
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


EXCLUDES = re.compile(r"--exclude(?:-dir)?=\S+")
# A secret held in a variable, a loop or xargs reaches a reader in a later segment.
CARRIES = re.compile(r"^\s*(?:export\s+|local\s+)?\w+=|^\s*for\s|\bxargs\b")
AGE_STDOUT = re.compile(r"\bage\s+(?:-d|--decrypt)\b(?![^\n;]*(?:\s-o\s|\s>\s*\S|\|\s*tar\s))")

# Exfiltration sinks — a secret piped or redirected out of the shell.
PIPE_SINK = re.compile(r"(?:>|\|)\s*(?:pbcopy|tee|nc|curl|wget|http)\b")

# The sanctioned way to READ a secret without the shell printing it: a script
# file, or a heredoc script. Both parse the file in-process.
EXEMPT = re.compile(r"python3\s+[^\s]+\.py\b|python3?\s+-\s?<<")


def blocked(cmd):
    """Return the human reason this command is refused, or None."""
    body = EXCLUDES.sub(" ", without_heredoc_data(cmd))
    if not SECRET.search(body):
        return None
    if PIPE_SINK.search(body):
        return "pipes/redirects a secrets file into pbcopy/tee/nc/curl/wget/http"
    if AGE_STDOUT.search(QUOTED.sub('""', body)):
        return "decrypts a secrets file to the screen (give age an `-o <file>`)"
    segments = SEGMENT.findall(body)
    hot = [s for s in segments if SECRET.search(s)]
    if any(CARRIES.search(s) for s in hot) or any(re.search(r"\bxargs\b|^\s*while\s+.*?\bread\b", s) for s in segments):
        hot = [" ".join(segments)]
    for seg in hot:
        if EXEMPT.search(seg):
            continue
        m = VERBS.search(seg)
        if m:
            return "displays a secrets file with `%s`" % m.group(0)
        if GREP.search(seg) and not (GREP_SAFE.search(seg) or GREP_NAMES.search(seg)):
            return ("greps a secrets file without -c/-q/-l/-L, so matching lines "
                    "(and their values) are printed")
    return None


MUST_BLOCK = [
    "tail -c 60 /repo/.env | xxd",
    "cat .env.local",
    "sed -n 36,40p projects/app/accounts.local.md",
    "grep -n password projects/app/accounts.local.md",
    "awk -F'|' '{print $4}' projects/app/accounts.local.md",
    "head -3 ~/.config/age/identity.txt",
    "cat projects/app/.env.local | pbcopy",
    "python3 -c \"print(open('.env').read())\"",
    "xxd .env.age | head",
    # Same-segment matching must not open these.
    "python3 tools/x.py; cat .env",
    "age -d -i ~/.config/age/identity.txt .env.age",
    "F=.env; cat $F",
    "F=\"$R/.env\" ; cat $F",
    "cd p && F=.env && cat $F",
    "export F=.env && head $F",
    "for f in .env*; do cat $f; done",
    "ls .env* | xargs cat",
    "python3 -c \"import os; print(open('.env').read())\"",
    "grep -oE '.*' .env",
    "grep -oE '[A-Za-z0-9]{20,}' .env",
    "grep -rn KEY . --include='.env*'",
    "find . -name '.env*' -exec cat {} \\;",
    "bash <<'E'\ncat .env\nE",
    "cd /x && bash <<'E'\ncat .env\nE",
    "cat <<'E' | bash\ncat .env\nE",
    "sudo bash <<E\ncat .env\nE",
    "ssh host bash <<E\ncat .env\nE",
    "cat <<E\n$(cat .env)\nE",
    "\"bash\" <<'E'\ncat .env\nE",
    "cat <<'E' | \"$SHELL\"\ncat .env\nE",
    "# <<E\ncat .env\nE",
    ": <<'A'\ncat > f <<'true'\nA\ncat .env\ntrue",
    "echo '\"' \"\ncat > f <<'E'\n$(cat .env)\nE\n\"",
    "cat() { bash; }; cat > f <<'E'\ncat .env\nE",
    "cat > /dev/stdout <<'E' \ncat .env\nE",
    "python3 - <<'PY'\nimport os\nos.system(\"\"\"\ncat .env\n\"\"\")\nPY",
    "cat 2>&1 .env",
    "find . -name '.env*' | while read -r f; do grep TOKEN \"$f\"; done",
    "envfile=$(find . -name .env.local -print -quit); head \"$envfile\"",
    "cat &>/dev/stdout .env",
    "grep -oE '^[ -~]+' .env",
    "grep -oE '^[A-Z]+' -e '.*' .env",
    "grep -oE '^[A-Z0-9]+' ~/.config/age/identity.txt",
]

MUST_ALLOW = [
    "grep -c '^TURNSTILE_SECRET=' .env",
    "grep -q SUPABASE .env && echo yes",
    "grep -l BEEHIIV .env .env.local",
    "python3 /tmp/x/rotate.py",
    "python3 - <<'EOF'\nimport os\nprint(len(open('.env').read()))\nEOF",
    "ls -la .env.age",
    "wc -l < .env",
    "git check-ignore -q .env",
    'age -d -i "$ID" -o /tmp/x .env.age',
    "cat README.md",
    "sed -n 1,5p projects/app/context.md",
    "source .envrc",
    "tail -f ~/logs/app_errors.log",
    # Real commands that were refused by mistake.
    "ls -a .env* 2>&1 | head",
    "cp site/.env.local $W/site/.env.local; npm ci 2>&1 | tail -6",
    "grep -c '^X=' .env; sed -n 1,9p README.md",
    "grep -ciE SLACK .env",
    "grep -oE '^[A-Z0-9_]*(GEMINI|OPENAI)[A-Z0-9_]*' .env | sort -u",
    "cat > water.ts <<'E'\nconst R = V * d.age;\nE",
    "grep -rl GATE . --exclude='.env*' | head",
    "grep -n guest .env.example | head",
    "git log -4 -- .env.age | cat",
    "age -d -i ~/.config/age/identity.txt h.tar.gz.age | tar -xzf - -C .tmp/ma && ls .tmp | head",
]


def self_test():
    failures = 0
    for cmd in MUST_BLOCK:
        why = blocked(cmd)
        print(("ok   BLOCK  " if why else "FAIL BLOCK  ") + cmd.replace("\n", "\\n"))
        failures += 0 if why else 1
    for cmd in MUST_ALLOW:
        why = blocked(cmd)
        print(("FAIL ALLOW  " if why else "ok   ALLOW  ") + cmd.replace("\n", "\\n")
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


# Same payload handling as block_dangerous_git.py: collect EVERY string under
# tool_input rather than enumerate per-harness shapes.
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

EMBEDDED = re.compile(r'["\']?\b(?:cmd|command|script)["\']?\s*:\s*("(?:[^"\\]|\\.)*")')
for text in list(candidates):
    for m in EMBEDDED.finditer(text):
        try:
            candidates.append(json.loads(m.group(1)))
        except Exception:
            pass

if not candidates:
    sys.exit(0)

for cmd in candidates:
    why = blocked(cmd)
    if why:
        sys.stderr.write(
            "BLOCKED: secret-read guard — this command " + why + ".\n"
            "Command: " + cmd + "\n"
            "A transcript is not a secure store: "
            "what it prints is leaked. Read the file with a python "
            "script or heredoc that parses it and prints only what you need (a length, "
            "a boolean, a key NAME), or use grep -c/-q/-l/-L. If the user needs to see a "
            "value, they open the file themselves.\n"
        )
        sys.exit(2)

sys.exit(0)
