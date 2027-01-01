#!/usr/bin/env python3
"""Check that the system's files still agree with each other.

Instruction files rot at the moment something changes: a file moves and a registry row stays,
a rule is edited and the copy another harness loads goes stale, a hook points at a script that
was renamed. Each check below turns one of those into a line you can act on.

  python3 tools/cantos/system_health_check.py           # every check; exit 1 on any FAIL
  python3 tools/cantos/system_health_check.py --quick   # the fast subset; prints only problems

The quick mode runs from the session-start hooks (.claude/settings.json, .codex/hooks.json) and
always exits 0, so it never blocks a session. `/wrap` runs the full mode. Standard library only.
What each rule protects: .assistants/cantos/north-star.md

Accessible by: all. Owner: cantos.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PASS, WARN, FAIL = "PASS", "WARN", "FAIL"

MAX_LINES, MAX_BYTES = 200, 24_000     # CLAUDE.md and every brain file
CODEX_DOC_BYTES = 32 * 1024            # Codex stops reading AGENTS.md here (project_doc_max_bytes)
AGY_RULE_BYTES = 24_000                # Antigravity truncates a rules file past this
MIN_FREE_GB = 5
HISTORY = ("archives/", "decisions/", "memory/", "docs/")   # old records may name old paths


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=False).stdout


def tracked(*pathspec):
    """Tracked files plus new ones that are not ignored."""
    out = git("ls-files", "--cached", "--others", "--exclude-standard", "--", *pathspec)
    return sorted({f for f in out.splitlines() if (ROOT / f).exists()})


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8", errors="ignore")


def verdict(problems, good, level=FAIL):
    if not problems:
        return PASS, good
    more = f" (+{len(problems) - 4} more)" if len(problems) > 4 else ""
    return level, "; ".join(problems[:4]) + more


def brain_files():
    return [str(p.relative_to(ROOT)) for p in sorted(ROOT.glob(".assistants/*/*.md")) if p.stem == p.parent.name]


def check_ceilings():
    """Long instruction files get followed less, and two harnesses cut them off."""
    bad = []
    for rel in ["CLAUDE.md", *brain_files()]:
        text = read(rel)
        lines, size = len(text.splitlines()), len(text.encode())
        if lines > MAX_LINES or size > MAX_BYTES:
            bad.append(f"{rel} is {lines} lines / {size} bytes (limit {MAX_LINES} / {MAX_BYTES})")
    if len(read("CLAUDE.md").encode()) > CODEX_DOC_BYTES:
        bad.append("AGENTS.md is past the 32 KiB Codex reads")
    for p in ROOT.glob(".agents/rules/*.md"):
        if p.stat().st_size > AGY_RULE_BYTES:
            bad.append(f"{p.relative_to(ROOT)} is past the 24 KB Antigravity reads")
    return verdict(bad, "instruction files are inside their limits")


def check_registry():
    """Every registered path exists, and every artifact is registered."""
    reg = read("registry/index.md")
    paths = {p.rstrip("/") for p in re.findall(r"`((?:tools|workflows|references|registry|context|\.assistants|\.claude)/[\w./-]+)`", reg)}
    bad = [f"row points at a missing path: {p}" for p in sorted(paths) if not (ROOT / p).exists()]
    for rel in tracked("tools", "workflows", "references", ".claude/skills", ".assistants"):
        skill = re.fullmatch(r"\.claude/skills/[^/]+/SKILL\.md", rel)
        if rel.startswith(".claude/skills/") and not skill:
            continue
        if rel.endswith((".gitkeep", "requirements.txt", "README.md")):
            continue
        if rel in paths or any(rel.startswith(p + "/") for p in paths if p.startswith("references/")):
            continue
        bad.append(f"not registered: {rel}")
    return verdict(bad, f"{len(paths)} registered paths, nothing unregistered")


def check_symlinks():
    bad = []
    for base in (".", ".claude", ".claude/agents", ".agents", ".codex"):
        d = ROOT / base
        for p in d.iterdir() if d.is_dir() else []:
            if p.is_symlink() and not p.exists():
                bad.append(f"{p.relative_to(ROOT)} -> {os.readlink(p)}")
    return verdict(bad, "no dead symlinks")


def check_hooks():
    """A hook whose script is missing fails open, and nothing says so."""
    bad, soft = [], []
    for rel in (".claude/settings.json", ".codex/hooks.json", ".agents/hooks.json"):
        if not (ROOT / rel).is_file():
            soft.append(f"{rel} is missing, so that harness has no hooks")
            continue
        text = read(rel)
        try:
            json.loads(text)
        except ValueError as e:
            bad.append(f"{rel} is not valid JSON ({e})")
            continue
        for script in sorted(set(re.findall(r"tools/[\w./-]+\.(?:py|sh)", text))):
            if not (ROOT / script).is_file():
                bad.append(f"{rel} runs a missing script: {script}")
            elif not os.access(ROOT / script, os.X_OK):
                bad.append(f"{script} is not executable (chmod +x)")
        if rel.startswith(".codex") and "CLAUDE_PROJECT_DIR" in text:
            bad.append(".codex/hooks.json uses $CLAUDE_PROJECT_DIR, which is empty in Codex")
        if not rel.startswith(".agents") and "block_dangerous_git" not in text:
            soft.append(f"{rel} does not run the destructive-git guard")
    if bad:
        return verdict(bad, "")
    return verdict(soft, "hooks are valid and every script exists", WARN)


def check_harnesses():
    """One real copy of each instruction file; the rest are links or generated."""
    bad = []
    agents = ROOT / "AGENTS.md"
    if not agents.is_symlink() or os.readlink(agents) != "CLAUDE.md":
        bad.append("AGENTS.md must be a symlink to CLAUDE.md (on Windows, turn on git core.symlinks)")
    skills = ROOT / ".agents" / "skills"
    if skills.resolve() != (ROOT / ".claude" / "skills").resolve():
        bad.append(".agents/skills must be a symlink to ../.claude/skills")
    for script in ("sync_agent_rules.py", "sync_codex_agents.py"):
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "cantos" / script), "--check"],
                           cwd=ROOT, capture_output=True, text=True, check=False)
        if r.returncode:
            bad.append(f"generated files are stale: run python3 tools/cantos/{script}")
    dead = [m for m in re.findall(r"^@(\S+)\s*$", read("CLAUDE.md"), re.M) if not (ROOT / m).is_file()]
    bad += [f"CLAUDE.md imports a missing file: {m}" for m in dead]
    return verdict(bad, "every harness loads the same instructions")


SECRET_FILE = re.compile(r"(^|/)(\.env(\.(?!example$|sample$|template$)[\w.-]+)?|[\w.-]+\.(pem|key|p12)|credentials[\w.-]*\.json)$")
SECRET_TEXT = re.compile(
    r"sk-(?:ant|proj)-[\w-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}|AKIA[0-9A-Z]{16}"
    r"|AIza[\w-]{35}|xox[bpars]-[\w-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----\s+[A-Za-z0-9+/]{20}")


def check_secrets():
    """Names the file, never the value."""
    bad = []
    for rel in tracked():
        p = ROOT / rel
        if SECRET_FILE.search(rel):
            bad.append(f"a secrets file is not ignored: {rel}")
        elif p.is_file() and not p.is_symlink() and p.stat().st_size < 1_000_000 and SECRET_TEXT.search(read(rel)):
            bad.append(f"{rel} contains what looks like a live key")
    return verdict(bad, "no keys in tracked files")


def check_references():
    """Backticked repo paths in live instruction files exist."""
    bad = []
    path = re.compile(r"`((?:tools|workflows|references|registry|context|\.assistants|\.claude|\.codex|\.agents)/[\w./-]+\.\w+)`")
    for rel in tracked("*.md"):
        if rel.startswith(HISTORY) or (ROOT / rel).is_symlink() or rel.startswith(".agents/"):
            continue
        for target in sorted(set(path.findall(read(rel)))):
            if not (ROOT / target).exists() and not git("check-ignore", target).strip():
                bad.append(f"{rel} names {target}")
    return verdict(bad, "every named path exists", WARN)


def check_skills():
    bad = []
    for p in sorted(ROOT.glob(".claude/skills/*/SKILL.md")):
        head = p.read_text(encoding="utf-8", errors="ignore").split("\n---", 1)[0]
        name = re.search(r"^name:\s*[\"']?([\w-]+)", head, re.M)
        if not name or name.group(1) != p.parent.name:
            bad.append(f"{p.parent.name}: frontmatter name does not match the folder")
        if not re.search(r"^description:\s*\S", head, re.M):
            bad.append(f"{p.parent.name}: no description, so nothing can trigger it")
    return verdict(bad, "every skill can be found by name")


def check_jobs():
    """A scheduled job that keeps failing is silent until someone reads its log."""
    state = ROOT / "logs" / "cantos" / "tick-state.json"
    if not state.is_file():
        return PASS, "no scheduled jobs have run here"
    failing = json.loads(state.read_text(encoding="utf-8")).get("failing", {})
    return verdict([f"{n} has failed since {d}" for n, d in sorted(failing.items())], "scheduled jobs are healthy", WARN)


def check_disk():
    free = shutil.disk_usage(ROOT).free / 1e9
    return verdict([] if free >= MIN_FREE_GB else [f"{free:.1f} GB free, under {MIN_FREE_GB} GB"], f"{free:.0f} GB free", WARN)


CHECKS = [  # name, function, in the quick set
    ("ceilings", check_ceilings, True),
    ("registry", check_registry, False),
    ("symlinks", check_symlinks, True),
    ("hooks", check_hooks, True),
    ("harnesses", check_harnesses, True),
    ("secrets", check_secrets, True),
    ("references", check_references, False),
    ("skills", check_skills, False),
    ("jobs", check_jobs, True),
    ("disk", check_disk, True),
]


def main():
    quick = "--quick" in sys.argv[1:]
    results = []
    for name, fn, fast in CHECKS:
        if quick and not fast:
            continue
        try:
            results.append((name, *fn()))
        except Exception as e:  # one broken check must not hide the others
            results.append((name, FAIL, f"the check itself failed: {e.__class__.__name__}: {e}"))
    if quick:
        bad = [r for r in results if r[1] != PASS]
        if bad:
            print(f"[cantos-health] {len(bad)} issue(s) at session start:")
            for name, status, note in bad:
                print(f"  {name} {status}: {note}")
        return 0
    for name, status, note in results:
        print(f"{status:<5} {name:<11} {note}")
    return 1 if any(r[1] == FAIL for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
