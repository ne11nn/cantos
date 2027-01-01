#!/usr/bin/env python3
"""Sync /rename session names from Claude Code, Codex, and Antigravity into tmux @name.

`tmux-bridge-mcp` addresses panes by their tmux `@name` user option, while each
CLI stores `/rename` titles in its own place:
  - Claude Code: tmux `pane_title` (e.g. `✳ marketing agency`)
  - Codex CLI:   `~/.codex/session_index.jsonl` (by session_id) and the TUI footer
  - Antigravity: `ConversationService/GetConversation` (`annotations.title`) and
                 `agy conversations list` (matched by `@cantos_agy_id`)

Running this script syncs live session names into `@name` (and falls back to
clean tool names like `claude`, `agy`, `codex` for unnamed panes) without
clobbering manual `tmux_name` overrides unless the `/rename` title changes.

Usage:
  python3 tools/cantos/tmux_bridge_sync.py [--quiet] [--hook claude|codex|agy]

Accessible by: all. Owner: cantos.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import socket
import subprocess
import sys
import urllib.request
from pathlib import Path
from typing import Any

TITLE_PREFIX_RE = re.compile(r"^[\s✳⠐⠂⠈⠠⠄⠁⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏●○◆◇▶•·\-–—]+")

GENERIC_TITLES = {
    "",
    "claude",
    "claude code",
    "codex",
    "agy",
    "antigravity",
    "bash",
    "zsh",
    "sh",
    "fish",
    "tmux",
    "node",
    "python",
    "python3",
    "default",
}

# Match the Codex TUI footer line:
#   "GPT-6.1 Terra medium · /path/to/dir · Session Name"
CODEX_FOOTER_RE = re.compile(r"^\s*\S[^·\n]+·\s*[^·\n]+·\s*(.+?)\s*$")


def tmux_base() -> list[str]:
    override = os.environ.get("TMUX_BRIDGE_SOCKET")
    if override and os.path.exists(override):
        return ["tmux", "-S", override]
    tmux_env = os.environ.get("TMUX", "")
    if tmux_env:
        sock = tmux_env.split(",")[0]
        if sock and os.path.exists(sock):
            return ["tmux", "-S", sock]
    return ["tmux"]


def run_tmux(args: list[str], timeout: float = 3.0) -> tuple[int, str]:
    try:
        r = subprocess.run(
            tmux_base() + args,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return r.returncode, r.stdout
    except (OSError, subprocess.SubprocessError):
        return 1, ""


def _process_children() -> dict[int, list[tuple[int, str, str]]]:
    children: dict[int, list[tuple[int, str, str]]] = {}
    try:
        r = subprocess.run(
            ["ps", "-eo", "pid=,ppid=,comm=,args="],
            capture_output=True,
            text=True,
            timeout=2.0,
        )
        if r.returncode != 0:
            return children
        for line in r.stdout.splitlines():
            parts = line.strip().split(None, 3)
            if len(parts) < 3:
                continue
            try:
                pid, ppid = int(parts[0]), int(parts[1])
            except ValueError:
                continue
            comm = parts[2]
            args = parts[3] if len(parts) > 3 else comm
            children.setdefault(ppid, []).append((pid, comm, args))
    except (OSError, subprocess.SubprocessError):
        pass
    return children


def _tool_from_proc(comm: str, args: str) -> str | None:
    c = comm.lower().strip()
    a = args.lower()
    if any(skip in a for skip in ("tmux_bridge", "tmux-bridge", "context-mode", "app-server")):
        return None
    if c == "claude" or re.search(r"(^|/|\s)claude(\s|$)", a):
        return "claude"
    if c == "codex" or re.search(r"(^|/|\s)codex(\s|$)", a):
        return "codex"
    if c == "agy" or re.search(r"(^|/|\s)agy(\s|$)", a):
        return "agy"
    return None


def detect_tool(pane_cmd: str, pane_pid: int, children: dict[int, list[tuple[int, str, str]]]) -> str | None:
    direct = _tool_from_proc(pane_cmd, pane_cmd)
    if direct:
        return direct
    q = [(pane_pid, 0)]
    seen = {pane_pid}
    while q:
        pid, depth = q.pop(0)
        if depth > 4:
            continue
        for cpid, comm, args in children.get(pid, []):
            t = _tool_from_proc(comm, args)
            if t:
                return t
            if cpid not in seen:
                seen.add(cpid)
                q.append((cpid, depth + 1))
    return None


def clean_title(raw: str) -> str:
    s = TITLE_PREFIX_RE.sub("", (raw or "").strip()).strip()
    host = socket.gethostname().lower()
    host_short = host.split(".")[0]
    if s.lower() in GENERIC_TITLES or s.lower() in {host, host_short}:
        return ""
    if re.match(r"^[\w.-]+@[\w.-]+[:\s]", s):
        return ""
    # Trim ellipsis suffixes from truncated list outputs
    s = s.rstrip("…").strip()
    if len(s) > 48:
        s = s[:48].rstrip()
    return s


def load_codex_session_titles() -> dict[str, str]:
    idx = Path.home() / ".codex" / "session_index.jsonl"
    titles: dict[str, str] = {}
    if not idx.is_file():
        return titles
    try:
        for line in idx.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except ValueError:
                continue
            sid = str(obj.get("id") or "").strip()
            tname = str(obj.get("thread_name") or "").strip()
            if sid and tname:
                titles[sid] = tname
    except OSError:
        pass
    return titles


def codex_footer_title(pane_id: str) -> str:
    rc, out = run_tmux(["capture-pane", "-t", pane_id, "-p", "-S", "-6"], timeout=2.0)
    if rc != 0:
        return ""
    for line in reversed(out.splitlines()):
        m = CODEX_FOOTER_RE.match(line)
        if m:
            candidate = clean_title(m.group(1))
            if candidate and not candidate.lower().startswith("for shortcuts"):
                return candidate
    return ""


def agy_current_conv_title(conv_id: str) -> str:
    addr = os.environ.get("ANTIGRAVITY_LS_ADDRESS", "").strip()
    token = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "").strip()
    if not addr or not token or not conv_id:
        return ""
    url = f"http://{addr}/product.v1.ConversationService/GetConversation"
    data = json.dumps({"conversationId": conv_id}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Connect-Protocol-Version": "1",
            "x-antigravity-csrf-token": token,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=1.5) as resp:
            obj = json.loads(resp.read().decode("utf-8", errors="ignore"))
        title = str((obj.get("annotations") or {}).get("title") or "").strip()
        return clean_title(title)
    except Exception:
        return ""


def load_agy_conv_titles() -> dict[str, tuple[str, str]]:
    """Return {conv_id: (status, title)} from `agy conversations list`."""
    out: dict[str, tuple[str, str]] = {}
    try:
        r = subprocess.run(
            ["agy", "conversations", "list"],
            capture_output=True,
            text=True,
            timeout=3.0,
        )
        if r.returncode != 0:
            return out
        for line in r.stdout.splitlines():
            m = re.match(
                r"^([0-9a-f-]{36})\s+\S+\s+\S+\s+\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}\s+(active|idle|running|cancelling)\s+(.+)$",
                line.strip(),
            )
            if m:
                cid, status, title = m.group(1), m.group(2), m.group(3).strip()
                out[cid] = (status, clean_title(title))
    except (OSError, subprocess.SubprocessError):
        pass
    return out


def set_pane_opt(pane_id: str, opt: str, val: str) -> None:
    run_tmux(["set-option", "-p", "-t", pane_id, opt, val], timeout=2.0)


def sync_all(current_agy_id: str = "", current_codex_id: str = "") -> list[dict[str, str]]:
    """Sync @name across all live Claude Code, Codex, and Antigravity panes."""
    fmt = (
        "#{pane_id}\t#{pane_pid}\t#{pane_current_command}\t#{pane_title}\t"
        "#{@name}\t#{@cantos_last_synced}\t#{@cantos_last_title}\t"
        "#{@cantos_agy_id}\t#{@cantos_codex_id}"
    )
    rc, raw = run_tmux(["list-panes", "-a", "-F", fmt], timeout=3.0)
    if rc != 0 or not raw.strip():
        return []

    children = _process_children()
    me_pane = os.environ.get("TMUX_PANE", "")
    panes: list[dict[str, Any]] = []

    for line in raw.splitlines():
        parts = line.split("\t")
        if len(parts) < 9:
            continue
        pane_id, pid_s, cmd, title, cur_name, last_synced, last_title, agy_id, codex_id = parts[:9]
        try:
            pid = int(pid_s)
        except ValueError:
            pid = -1
        tool = detect_tool(cmd, pid, children)
        if not tool:
            continue
        if pane_id == me_pane:
            if current_agy_id and current_agy_id != agy_id:
                agy_id = current_agy_id
                set_pane_opt(pane_id, "@cantos_agy_id", agy_id)
            if current_codex_id and current_codex_id != codex_id:
                codex_id = current_codex_id
                set_pane_opt(pane_id, "@cantos_codex_id", codex_id)
        panes.append(
            {
                "pane_id": pane_id,
                "tool": tool,
                "pane_title": title,
                "cur_name": cur_name.strip(),
                "last_synced": last_synced.strip(),
                "last_title": last_title.strip(),
                "agy_id": agy_id.strip(),
                "codex_id": codex_id.strip(),
            }
        )

    if not panes:
        return []

    has_codex = any(p["tool"] == "codex" for p in panes)
    agy_panes = [p for p in panes if p["tool"] == "agy"]
    codex_titles = load_codex_session_titles() if has_codex else {}

    # Fetch agy titles only when needed (and fast-path via local API for current pane)
    agy_list_cache: dict[str, tuple[str, str]] | None = None
    env_agy_id = current_agy_id or os.environ.get("ANTIGRAVITY_CONVERSATION_ID", "")

    for p in panes:
        detected = ""
        if p["tool"] == "claude":
            detected = clean_title(p["pane_title"])
        elif p["tool"] == "codex":
            if p["codex_id"] and p["codex_id"] in codex_titles:
                detected = clean_title(codex_titles[p["codex_id"]])
            if not detected:
                # Codex sets pane_title to "<session name> | <folder>" on /rename
                raw_codex_title = p["pane_title"].split(" | ", 1)[0]
                detected = clean_title(raw_codex_title)
            if not detected:
                detected = codex_footer_title(p["pane_id"])
        elif p["tool"] == "agy":
            # Prefer live localhost API if this is our own pane
            if p["pane_id"] == me_pane and env_agy_id:
                detected = agy_current_conv_title(env_agy_id)
            if not detected:
                if agy_list_cache is None:
                    agy_list_cache = load_agy_conv_titles()
                if p["agy_id"] and p["agy_id"] in agy_list_cache:
                    detected = agy_list_cache[p["agy_id"]][1]
                elif len(agy_panes) == 1:
                    # Single agy pane without stored id: match the sole active conversation
                    active = [t for st, t in agy_list_cache.values() if st in {"active", "running"} and t]
                    if len(active) == 1:
                        detected = active[0]
            if not detected:
                detected = clean_title(p["pane_title"])
        p["detected_title"] = detected

    # Deduplicate and apply @name while respecting manual tmux_name overrides
    used_names: set[str] = set()
    updates: list[dict[str, str]] = []

    # First pass: keep manual overrides and detected /rename titles
    unnamed: list[dict[str, Any]] = []
    for p in panes:
        cur = p["cur_name"]
        last_synced = p["last_synced"]
        last_title = p["last_title"]
        detected = p["detected_title"]

        manual_override = bool(cur and cur != last_synced)
        title_changed = bool(detected and detected != last_title)

        if manual_override and not title_changed:
            # User explicitly set @name via tmux_name and /rename hasn't changed since
            used_names.add(cur.lower())
            p["final_name"] = cur
            p["should_write"] = False
        elif detected:
            p["want_name"] = detected
            p["should_write"] = True
        elif cur:
            used_names.add(cur.lower())
            p["final_name"] = cur
            p["should_write"] = False
        else:
            unnamed.append(p)

    # Assign unique names to detected /rename titles
    for p in panes:
        if "want_name" not in p:
            continue
        base = p["want_name"]
        unique = base
        n = 2
        while unique.lower() in used_names:
            unique = f"{base}-{n}"
            n += 1
        used_names.add(unique.lower())
        p["final_name"] = unique

    # Second pass: clean auto-fallback names for unnamed panes (claude, agy, codex)
    by_tool: dict[str, list[dict[str, Any]]] = {}
    for p in unnamed:
        by_tool.setdefault(p["tool"], []).append(p)
    for tool, plist in by_tool.items():
        plist.sort(key=lambda x: int(x["pane_id"].lstrip("%") or 0))
        for idx, p in enumerate(plist, start=1):
            base = tool if (len(plist) == 1 and tool.lower() not in used_names) else f"{tool}-{idx}"
            unique = base
            n = idx
            while unique.lower() in used_names:
                n += 1
                unique = f"{tool}-{n}"
            used_names.add(unique.lower())
            p["final_name"] = unique
            p["should_write"] = True

    for p in panes:
        final_name = p.get("final_name", "")
        if not final_name:
            continue
        if p.get("should_write") and (
            final_name != p["cur_name"]
            or final_name != p["last_synced"]
            or p["detected_title"] != p["last_title"]
        ):
            set_pane_opt(p["pane_id"], "@name", final_name)
            set_pane_opt(p["pane_id"], "@cantos_last_synced", final_name)
            if p["detected_title"]:
                set_pane_opt(p["pane_id"], "@cantos_last_title", p["detected_title"])
            updates.append({"pane_id": p["pane_id"], "tool": p["tool"], "name": final_name})

    return updates


def handle_hook(tool: str) -> None:
    raw = ""
    try:
        if not sys.stdin.isatty():
            raw = sys.stdin.read()
    except OSError:
        raw = ""
    payload: dict[str, Any] = {}
    if raw.strip():
        try:
            payload = json.loads(raw)
        except ValueError:
            payload = {}

    # For Antigravity PreInvocation, only run on invocationNum == 0 to stay fast
    if tool == "agy" and payload.get("hookEventName") == "PreInvocation":
        inv = payload.get("invocationNum", 0)
        if inv != 0:
            print("{}")
            return

    agy_id = ""
    codex_id = ""
    if tool == "agy":
        agy_id = str(payload.get("conversationId") or os.environ.get("ANTIGRAVITY_CONVERSATION_ID", "")).strip()
    elif tool == "codex":
        codex_id = str(payload.get("session_id") or payload.get("sessionId") or "").strip()

    try:
        sync_all(current_agy_id=agy_id, current_codex_id=codex_id)
    except Exception:
        pass

    if tool == "agy":
        print("{}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sync CLI /rename titles to tmux @name labels")
    parser.add_argument("--quiet", action="store_true", help="Suppress output")
    parser.add_argument("--hook", choices=["claude", "codex", "agy"], default="", help="Run as a CLI lifecycle hook")
    args = parser.parse_args(argv)

    if args.hook:
        handle_hook(args.hook)
        return 0

    updates = sync_all()
    if not args.quiet:
        if updates:
            for u in updates:
                print(f"{u['pane_id']} ({u['tool']}) -> @name={u['name']}")
        else:
            print("all pane names already synced")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
