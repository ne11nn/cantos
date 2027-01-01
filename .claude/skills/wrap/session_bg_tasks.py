#!/usr/bin/env python3
"""List the background work THIS session still has running, so /wrap can stop it.

Exiting Claude Code while a harness-tracked task is live opens a blocking prompt:
"Background work is running. The following will stop when you exit" with the
choices "Exit and stop tasks" / "Move to background and exit" (seen in Claude
Code 2.1.276). /wrap's last step stops everything this lists, so the user exits
straight through. Claude Code only: it reads that harness's transcript format.

Why read the transcript rather than trust the model's memory: after compaction
the task IDs are gone from context, and there is no tool that lists live tasks.
The transcript records both sides of the protocol in structured fields:

  launch   tool_result `toolUseResult`:
             backgroundTaskId           Bash run_in_background, or a command
                                        auto-moved to the background
             taskId (Monitor, Workflow) monitor / workflow
             status "async_launched"    background Agent (agentId)
             status "forked"+background background Skill (agentId)
             status "teammate_spawned"  named agent-team hand (agent_id)
  end      `<task-notification>` whose <status> is completed|failed|killed|stopped,
             carried by queue-operation `content`, attachment `prompt`, or a user
             message. Only text that STARTS with the tag counts, so a tool_result
             quoting a notification (a grep over transcripts) never closes a task.
           or a TaskStop (KillShell) call that succeeded or said "No task found".

Teammates never post a task-notification, so a teammate is listed until a
TaskStop names it; TaskStop on one that already ended just says "No task found".
Whether an IDLE teammate appears in the exit prompt is unverified; stopping it
at /wrap is harmless either way, since every hand is done by then.
Hands' own background tasks are read from <session>/subagents/*.jsonl too.

Usage:
  session_bg_tasks.py                 current session ($CLAUDE_CODE_SESSION_ID)
  session_bg_tasks.py --transcript P  a specific transcript
  session_bg_tasks.py --selftest
Exit 0 when nothing is open, 1 when something is, 2 when no transcript is found.
"""

import glob
import json
import os
import re
import sys
import tempfile

TERMINAL = {"completed", "failed", "killed", "stopped"}
NOTIF = re.compile(r"<task-id>([^<]+)</task-id>.*?<status>([a-z_]+)</status>", re.S)
STOP_TOOLS = {"TaskStop", "KillShell", "KillBash"}


def result_text(block):
    c = block.get("content")
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return " ".join(x.get("text", "") for x in c if isinstance(x, dict))
    return ""


def notification_texts(rec):
    """Texts that ARE a task-notification (never a tool_result quoting one)."""
    out = []
    if rec.get("type") == "queue-operation" and isinstance(rec.get("content"), str):
        out.append(rec["content"])
    att = rec.get("attachment")
    if isinstance(att, dict) and isinstance(att.get("prompt"), str):
        out.append(att["prompt"])
    if rec.get("type") == "user":
        c = (rec.get("message") or {}).get("content")
        if isinstance(c, str):
            out.append(c)
        elif isinstance(c, list):
            out += [b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text"]
    return [t for t in out if t.lstrip().startswith("<task-notification>")]


def one_line(s, n=90):
    s = " ".join(str(s or "").split())
    return s if len(s) <= n else s[: n - 1] + "…"


def scan(path, tasks, closed):
    uses = {}  # tool_use_id -> (name, input)
    with open(path, errors="ignore") as f:
        for line in f:
            try:
                rec = json.loads(line)
            except Exception:
                continue
            for text in notification_texts(rec):
                for tid, status in NOTIF.findall(text):
                    if status in TERMINAL:
                        closed.add(tid)
            content = (rec.get("message") or {}).get("content")
            if not isinstance(content, list):
                continue
            tur = rec.get("toolUseResult")
            for b in content:
                if not isinstance(b, dict):
                    continue
                if b.get("type") == "tool_use":
                    uses[b.get("id")] = (b.get("name"), b.get("input") or {})
                    continue
                if b.get("type") != "tool_result":
                    continue
                name, inp = uses.get(b.get("tool_use_id"), (None, {}))
                if name in STOP_TOOLS:
                    tid = inp.get("task_id") or inp.get("shell_id")
                    if tid and (not b.get("is_error") or "No task found" in result_text(b)):
                        closed.add(tid)
                    continue
                if not isinstance(tur, dict):
                    continue
                if tur.get("backgroundTaskId"):
                    tasks.setdefault(tur["backgroundTaskId"], ("shell", inp.get("command")))
                elif name == "Monitor" and tur.get("taskId"):
                    tasks.setdefault(tur["taskId"], ("monitor", inp.get("description") or inp.get("command")))
                elif name == "Workflow" and tur.get("taskId"):
                    tasks.setdefault(tur["taskId"], ("workflow", tur.get("workflowName") or inp.get("name")))
                elif tur.get("status") == "async_launched" and tur.get("agentId"):
                    tasks.setdefault(tur["agentId"], ("agent", inp.get("name") or tur.get("description")))
                elif tur.get("status") == "forked" and tur.get("background") and tur.get("agentId"):
                    tasks.setdefault(tur["agentId"], ("skill", tur.get("commandName")))
                elif tur.get("status") == "teammate_spawned" and (tur.get("name") or tur.get("agent_id")):
                    # TaskStop takes the bare name; the name@team id is the fallback.
                    tid = tur.get("name") or tur.get("agent_id")
                    tasks.setdefault(tid, ("teammate", tur.get("agent_id")))


def open_tasks(main_path):
    tasks, closed = {}, set()
    base = main_path[: -len(".jsonl")]
    for p in [main_path] + sorted(glob.glob(os.path.join(base, "subagents", "*.jsonl"))):
        scan(p, tasks, closed)
    # a teammate stopped by its name@team id is as closed as one stopped by name
    return [(tid, kind, desc) for tid, (kind, desc) in tasks.items()
            if tid not in closed and not (kind == "teammate" and desc in closed)]


def find_transcript():
    sid = os.environ.get("CLAUDE_CODE_SESSION_ID")
    if not sid:
        return None
    hits = glob.glob(os.path.expanduser(f"~/.claude/projects/*/{sid}.jsonl"))
    return max(hits, key=os.path.getmtime) if hits else None


def report(path):
    items = open_tasks(path)
    sid = os.path.basename(path)[: -len(".jsonl")]
    if not items:
        print(f"0 open in session {sid} - exit will not show the background-work prompt.")
        return 0
    for tid, kind, desc in items:
        print(f"{tid}\t{kind}\t{one_line(desc)}")
    print(f"{len(items)} open in session {sid} - TaskStop each id above, then re-run until 0.")
    return 1


def selftest():
    q = '<task-notification>\n<task-id>{}</task-id>\n<status>{}</status>\n</task-notification>'
    lines = [
        # shell launched, then completed via a queued notification
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "u1", "name": "Bash",
            "input": {"command": "npm run build 2>&1 | tee \"build log.txt\"; echo 'done — ✓'"}}]}},
        {"type": "user", "toolUseResult": {"backgroundTaskId": "bdone0001", "stdout": ""},
         "message": {"content": [{"type": "tool_result", "tool_use_id": "u1",
             "content": "Command running in background with ID: bdone0001."}]}},
        {"type": "queue-operation", "operation": "enqueue", "content": q.format("bdone0001", "completed")},
        # shell still running; a grep result QUOTING a 'completed' notice must not close it
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "u2", "name": "Bash",
            "input": {"command": "python3 -m http.server 3041"}}]}},
        {"type": "user", "toolUseResult": {"backgroundTaskId": "blive0002"},
         "message": {"content": [{"type": "tool_result", "tool_use_id": "u2", "content": "running"}]}},
        {"type": "user", "toolUseResult": {"stdout": q.format("blive0002", "completed")},
         "message": {"content": [{"type": "tool_result", "tool_use_id": "u9",
             "content": "x.jsonl:" + q.format("blive0002", "completed")}]}},
        # monitor with an interim 'running' notice stays open
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "u3", "name": "Monitor",
            "input": {"description": "watch deploy"}}]}},
        {"type": "user", "toolUseResult": {"taskId": "bmon00003", "persistent": False},
         "message": {"content": [{"type": "tool_result", "tool_use_id": "u3", "content": "Monitor started"}]}},
        {"type": "attachment", "attachment": {"type": "queued_command", "prompt": q.format("bmon00003", "running")}},
        # background agent closed by TaskStop
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "u4", "name": "Agent",
            "input": {"name": "build-hand", "prompt": "…"}}]}},
        {"type": "user", "toolUseResult": {"status": "async_launched", "agentId": "a1b2c3", "isAsync": True},
         "message": {"content": [{"type": "tool_result", "tool_use_id": "u4", "content": "launched"}]}},
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "u5", "name": "TaskStop",
            "input": {"task_id": "a1b2c3"}}]}},
        {"type": "user", "toolUseResult": {"task_id": "a1b2c3"},
         "message": {"content": [{"type": "tool_result", "tool_use_id": "u5", "content": "Successfully stopped"}]}},
        # workflow whose TaskStop FAILED for another reason stays open
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "u6", "name": "Workflow",
            "input": {"script": "…"}}]}},
        {"type": "user", "toolUseResult": {"status": "async_launched", "taskId": "wflow0006", "workflowName": "review"},
         "message": {"content": [{"type": "tool_result", "tool_use_id": "u6", "content": "launched"}]}},
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "u7", "name": "TaskStop",
            "input": {"task_id": "wflow0006"}}]}},
        {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "u7",
            "is_error": True, "content": "permission denied"}]}},
        # teammate: open until a TaskStop names it; "No task found" closes it
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "u8", "name": "Agent",
            "input": {"name": "test-hand"}}]}},
        {"type": "user", "toolUseResult": {"status": "teammate_spawned", "name": "test-hand", "agent_id": "test-hand@session-x"},
         "message": {"content": [{"type": "tool_result", "tool_use_id": "u8", "content": "spawned"}]}},
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "u10", "name": "Agent",
            "input": {"name": "old-hand"}}]}},
        {"type": "user", "toolUseResult": {"status": "teammate_spawned", "name": "old-hand", "agent_id": "old-hand@session-x"},
         "message": {"content": [{"type": "tool_result", "tool_use_id": "u10", "content": "spawned"}]}},
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "u11", "name": "TaskStop",
            "input": {"task_id": "old-hand"}}]}},
        {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "u11",
            "is_error": True, "content": "No task found with ID: old-hand"}]}},
    ]
    sub = [
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "s1", "name": "Bash",
            "input": {"command": "npm run render"}}]}},
        {"type": "user", "toolUseResult": {"backgroundTaskId": "bsub00001"},
         "message": {"content": [{"type": "tool_result", "tool_use_id": "s1", "content": "running"}]}},
    ]
    with tempfile.TemporaryDirectory() as d:
        main = os.path.join(d, "sess.jsonl")
        with open(main, "w") as f:
            f.write("\n".join(json.dumps(x) for x in lines) + "\nnot json\n")
        os.makedirs(os.path.join(d, "sess", "subagents"))
        with open(os.path.join(d, "sess", "subagents", "agent-1.jsonl"), "w") as f:
            f.write("\n".join(json.dumps(x) for x in sub) + "\n")
        got = {tid: kind for tid, kind, _ in open_tasks(main)}
    want = {"blive0002": "shell", "bmon00003": "monitor", "wflow0006": "workflow",
            "test-hand": "teammate", "bsub00001": "shell"}
    if got != want:
        print(f"SELFTEST FAIL\n  got  {sorted(got.items())}\n  want {sorted(want.items())}")
        return 1
    print("SELFTEST PASS")
    return 0


def main():
    args = sys.argv[1:]
    if "--selftest" in args:
        return selftest()
    path = args[args.index("--transcript") + 1] if "--transcript" in args else find_transcript()
    if not path or not os.path.exists(path):
        print("no transcript found (CLAUDE_CODE_SESSION_ID unset or file missing) - "
              "not a Claude Code session, or pass --transcript.")
        return 2
    return report(path)


if __name__ == "__main__":
    sys.exit(main())
