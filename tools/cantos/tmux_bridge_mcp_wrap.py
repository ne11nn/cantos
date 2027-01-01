#!/usr/bin/env python3
"""Thin MCP stdio wrapper around `tmux-bridge-mcp` that auto-syncs /rename titles.

Runs `tmux_bridge_sync.sync_all()` right before any pane-targeting `tmux-bridge`
tool call (`tmux_list`, `tmux_resolve`, `tmux_read`, `tmux_message`, `tmux_keys`,
`tmux_type`) so `/rename` names from Claude Code, Codex, and Antigravity are
always up to date as `@name` labels without manual `tmux_name` calls.

Accessible by: all. Owner: cantos.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tmux_bridge_sync  # noqa: E402

SYNC_TOOLS = {
    "tmux_list",
    "tmux_resolve",
    "tmux_read",
    "tmux_message",
    "tmux_keys",
    "tmux_type",
}


def resolve_upstream_cmd() -> list[str]:
    override = os.environ.get("TMUX_BRIDGE_BIN", "").strip()
    if override and os.path.exists(override):
        return [override]
    local_bin = Path.home() / ".local" / "bin" / "tmux-bridge-mcp"
    if local_bin.is_file() and os.access(local_bin, os.X_OK):
        return [str(local_bin)]
    found = shutil.which("tmux-bridge-mcp")
    if found:
        return [found]
    return ["npx", "-y", "tmux-bridge-mcp"]


def maybe_sync(raw_json: bytes) -> None:
    try:
        msg = json.loads(raw_json.decode("utf-8", errors="ignore"))
    except ValueError:
        return
    if msg.get("method") == "tools/call":
        tname = str((msg.get("params") or {}).get("name") or "")
        if tname in SYNC_TOOLS:
            try:
                tmux_bridge_sync.sync_all()
            except Exception:
                pass


def pump_stdout(proc_stdout) -> None:
    out = sys.stdout.buffer
    try:
        while True:
            chunk = proc_stdout.read(4096)
            if not chunk:
                break
            out.write(chunk)
            out.flush()
    except OSError:
        pass


def main() -> int:
    cmd = resolve_upstream_cmd()
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=sys.stderr,
        bufsize=0,
    )
    assert proc.stdin is not None and proc.stdout is not None

    t = threading.Thread(target=pump_stdout, args=(proc.stdout,), daemon=True)
    t.start()

    stdin = sys.stdin.buffer
    try:
        while True:
            line = stdin.readline()
            if not line:
                break
            stripped = line.strip()
            if stripped.startswith(b"{"):
                maybe_sync(stripped)
                proc.stdin.write(line)
                proc.stdin.flush()
            elif stripped.lower().startswith(b"content-length:"):
                headers = [line]
                length = int(stripped.split(b":", 1)[1].strip())
                while True:
                    hdr = stdin.readline()
                    headers.append(hdr)
                    if not hdr or hdr in (b"\r\n", b"\n"):
                        break
                body = stdin.read(length)
                if not body:
                    break
                maybe_sync(body)
                for h in headers:
                    proc.stdin.write(h)
                proc.stdin.write(body)
                proc.stdin.flush()
            else:
                proc.stdin.write(line)
                proc.stdin.flush()
    except (BrokenPipeError, KeyboardInterrupt, OSError):
        pass
    finally:
        try:
            proc.stdin.close()
        except OSError:
            pass
        proc.wait()
        t.join(timeout=2.0)
    return proc.returncode or 0


if __name__ == "__main__":
    raise SystemExit(main())
