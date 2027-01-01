#!/usr/bin/env python3
"""complement_proof.py -- prove a trim or migration dropped nothing.

For each file given, take every sentence (>= MIN_CHARS) from the file at BASE
(default HEAD) and report the ones that appear nowhere in the live pool: the
file itself, references/**, context/**, projects/*/context*.md, archives/**.
Whitespace is normalised; everything else must match byte-for-byte, so a
sentence the trim REWORDED is listed too -- read the list, never just count it.

Usage:
    python3 .claude/skills/wrap/complement_proof.py CLAUDE.md .claude/rules/sub-agents.md
    python3 .claude/skills/wrap/complement_proof.py --base origin/main context/work.md
    python3 .claude/skills/wrap/complement_proof.py --self-test

Exit 0 when nothing is missing, 1 otherwise (2 on a --self-test failure).
"""
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[3]
MIN_CHARS = 60
POOL_GLOBS = ["references/**/*.md", "context/*.md", "projects/*/context*.md", "archives/**/*.md"]


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", norm(text)) if len(s.strip()) >= MIN_CHARS]


def pool(files):
    paths = set(files)
    for g in POOL_GLOBS:
        paths.update(str(p) for p in REPO.glob(g))
    chunks = []
    for p in paths:
        try:
            chunks.append(pathlib.Path(p).read_text(encoding="utf-8", errors="ignore"))
        except OSError:
            pass
    return norm("\n".join(chunks))


def base_text(rel, base):
    r = subprocess.run(["git", "show", f"{base}:{rel}"], cwd=REPO, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def check(files, base="HEAD"):
    live = pool([str(REPO / f) for f in files])
    return {f: [s for s in sentences(base_text(f, base)) if s not in live] for f in files}


def self_test():
    kept = "This sentence is long enough to count and it is still in the live pool today."
    lost = "This sentence is long enough to count but it was dropped without a destination."
    live = norm(kept + "\n")
    assert [x for x in sentences(kept + " " + lost) if x not in live] == [lost]
    assert sentences("Too short.") == []
    print("self-test ok")


def main(argv):
    if "--self-test" in argv:
        try:
            self_test()
        except AssertionError as e:
            print(f"self-test FAILED: {e}", file=sys.stderr)
            return 2
        return 0
    base = "HEAD"
    files = []
    it = iter(argv)
    for a in it:
        if a == "--base":
            base = next(it)
        else:
            files.append(a)
    if not files:
        print(__doc__)
        return 2
    missing = check(files, base)
    total = 0
    for f, sents in missing.items():
        print(f"{f}: {len(sents)} sentence(s) from {base} not found anywhere live")
        for s in sents:
            print("  -", s[:200])
        total += len(sents)
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
