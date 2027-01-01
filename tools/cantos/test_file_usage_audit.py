#!/usr/bin/env python3
"""Tests for file_usage_audit.py — stdlib only, no pytest dependency.
Run: python3 tools/cantos/test_file_usage_audit.py  (exit 0 = pass)."""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import file_usage_audit as fua  # noqa: E402


def test_iter_read_paths_counts_reads():
    with tempfile.TemporaryDirectory() as d:
        dirp = Path(d)
        line = json.dumps({
            "timestamp": "2026-06-02T10:00:00Z",
            "message": {"role": "assistant", "content": [
                {"type": "tool_use", "name": "Read",
                 "input": {"file_path": "/abs/references/gotchas.md"}},
                {"type": "tool_use", "name": "Grep",
                 "input": {"pattern": "x"}},
            ]},
        })
        (dirp / "s1.jsonl").write_text(line + "\n")
        assert list(fua.iter_read_paths(dirp)) == [
            ("/abs/references/gotchas.md", "2026-06-02T10:00:00Z")
        ]


def test_iter_read_paths_ignores_non_read_and_bad_json():
    with tempfile.TemporaryDirectory() as d:
        dirp = Path(d)
        (dirp / "s.jsonl").write_text(
            "not json\n"
            + json.dumps({"message": {"content": [
                {"type": "tool_use", "name": "Bash", "input": {"command": "ls"}}
            ]}}) + "\n"
        )
        assert list(fua.iter_read_paths(dirp)) == []


def test_iter_read_paths_missing_dir_is_empty():
    assert list(fua.iter_read_paths(Path("/no/such/dir/xyz"))) == []


def test_worktree_path_counts_as_main_path():
    p = fua.MAIN_CHECKOUT / ".claude/worktrees/some-branch/references/gotchas.md"
    assert fua.rel_to_project(p) == "references/gotchas.md"
    assert fua.rel_to_project(fua.PROJECT_ROOT / "references/gotchas.md") == "references/gotchas.md"
    assert fua.rel_to_project("/elsewhere/references/gotchas.md") is None


def test_date_range_spans_sessions():
    with tempfile.TemporaryDirectory() as d:
        dirp = Path(d)
        for name, day in (("a", "20"), ("b", "23")):
            (dirp / f"{name}.jsonl").write_text(
                "not json\n" + json.dumps({"timestamp": f"2026-12-{day}T10:00:00Z"}) + "\n")
        assert fua.session_date_range(dirp) == ("2026-12-20", "2026-12-23")


def test_no_transcripts_exits_2():
    real = fua.TRANSCRIPT_DIR
    fua.TRANSCRIPT_DIR = Path("/no/such/dir/xyz")
    try:
        assert fua.main() == 2
    finally:
        fua.TRANSCRIPT_DIR = real


if __name__ == "__main__":
    failures = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS {name}")
            except AssertionError as e:
                failures += 1
                print(f"FAIL {name}: {e}")
    sys.exit(1 if failures else 0)
