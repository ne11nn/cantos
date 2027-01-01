#!/usr/bin/env python3
"""One scheduler for every Cantos job.

Cron (or launchd) starts this script every few minutes. The script decides what is due, so a
new job is one row in JOBS below and the crontab never changes.

Why one tick and not one cron line per job:
  - A machine that was asleep or off at 07:00 still runs the 07:00 job later that day.
  - The timezone is read on every tick, so a laptop that travels keeps local time. (macOS pins
    a launchd StartCalendarInterval job to the timezone in which it was first registered.)
  - Two ticks never overlap, a backlog of one job collapses into one run, and a job that fails
    gets one retry before it is reported.

  python3 tools/cantos/scheduled_tick.py              # run what is due
  python3 tools/cantos/scheduled_tick.py --dry-run    # show what is due, run nothing
  python3 tools/cantos/scheduled_tick.py --prime      # mark today's earlier slots done, run nothing
  python3 tools/cantos/scheduled_tick.py --self-test  # check the scheduling logic

Install it (one line in `crontab -e`, with the path of your clone):
  */5 * * * * cd "$HOME/cantos" && python3 tools/cantos/scheduled_tick.py >> logs/cantos/tick.log 2>&1

To get a message when a job fails, set CANTOS_NOTIFY_CMD in the crontab to a command that reads
the message on stdin. Run the tick on ONE machine only, or every job runs twice.

Accessible by: all. Owner: cantos.
"""
import fcntl
import json
import os
import socket
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LOGS = REPO / "logs" / "cantos"
STATE = LOGS / "tick-state.json"
ONLINE_HOSTS = ("github.com", "www.google.com")


def agent(prompt, harness="claude", tools="Read,Write"):
    """A headless run of a coding harness. Nobody is there to approve a prompt, so keep the
    permissions small and leave out anything that sends, publishes or deletes. Start the harness
    here by hand once first and trust the folder, or Codex runs without your context and guards."""
    return {
        "claude": ["claude", "-p", prompt, "--allowedTools", tools],
        "codex": ["codex", "exec", "--sandbox", "workspace-write", prompt],
        "antigravity": ["agy", "-p", prompt, "--mode", "accept-edits"],
    }[harness]


# (name, weekday, times, command)
# weekday: None for every day, or a list with Monday as 0 and Sunday as 6.
# times:   local wall-clock times. Each time runs once a day.
# command: a list. It starts in the repo root.
JOBS = [
    # ("plan", [0, 1, 2, 3, 4], ["07:00"],
    #  agent("Read context/work.md and write today's plan to logs/today.md")),
    # ("health", [0], ["09:00"],
    #  [sys.executable, "tools/cantos/system_health_check.py"]),
]


def due(now, jobs, done):
    """[(name, command, [slot keys])] for each job with a slot that has passed and not run today."""
    today, out = now.date().isoformat(), []
    for name, weekdays, times, command in jobs:
        if weekdays is not None and now.weekday() not in weekdays:
            continue
        keys = [f"{name}@{t}" for t in times
                if tuple(map(int, t.split(":"))) <= (now.hour, now.minute) and done.get(f"{name}@{t}") != today]
        if keys:  # several missed slots of one job are one run
            out.append((name, command, keys))
    return out


def settle(state, name, keys, ok, today):
    """Record an outcome. Returns "ok", "retry" (slot stays due) or "failed"."""
    if ok:
        state["retry"].pop(name, None)
        state["failing"].pop(name, None)
    elif state["retry"].get(name) != today:
        state["retry"][name] = today
        return "retry"
    else:
        state["failing"].setdefault(name, today)
    state["done"].update(dict.fromkeys(keys, today))
    return "ok" if ok else "failed"


def online(wait=60, step=5):
    """A laptop that just woke has no network yet. Wait for it, and do not blame the job."""
    for _ in range(wait // step):
        for host in ONLINE_HOSTS:
            try:
                socket.getaddrinfo(host, 443)
                return True
            except OSError:
                pass
        time.sleep(step)
    return False


def run(name, command, now):
    """Run one job with its output in its own log. Cron has a bare PATH, so add the usual places."""
    home = Path.home()
    env = dict(os.environ)
    env["PATH"] = os.pathsep.join([str(home / ".local/bin"), str(home / ".npm-global/bin"), "/opt/homebrew/bin",
                                   "/usr/local/bin", env.get("PATH", "/usr/bin:/bin")])
    with (LOGS / f"{name}.log").open("a", encoding="utf-8") as log:
        log.write(f"\n=== {now.isoformat(timespec='seconds')} ===\n")
        log.flush()
        try:
            return subprocess.run(command, cwd=REPO, env=env, stdin=subprocess.DEVNULL,
                                  stdout=log, stderr=log, check=False).returncode == 0
        except OSError as e:
            log.write(f"could not start: {e}\n")
            return False


def notify(text):
    print(f"[tick] {text}")
    command = os.environ.get("CANTOS_NOTIFY_CMD")
    if command:
        subprocess.run(command, shell=True, input=text, text=True, timeout=60, check=False)


def load():
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.is_file() else {}
    return {"done": {}, "retry": {}, "failing": {}, **state}


def save(state, today):
    state["done"] = {k: v for k, v in state["done"].items() if v == today}
    state["retry"] = {k: v for k, v in state["retry"].items() if v == today}
    STATE.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def main(args):
    if "--self-test" in args:
        return self_test()
    now = datetime.now().astimezone()
    today = now.date().isoformat()
    if "--dry-run" in args:
        pending = due(now, JOBS, load()["done"])
        print("\n".join(f"due: {name} ({', '.join(keys)})" for name, _, keys in pending) or f"nothing due at {now:%H:%M %Z}")
        return 0

    LOGS.mkdir(parents=True, exist_ok=True)
    lock = (LOGS / "tick.lock").open("w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return 0  # the last tick is still working; nothing is lost, the slots stay due

    prime = "--prime" in args or not STATE.is_file()  # a first run must not fire the whole day at once
    state = load()
    pending = due(now, JOBS, state["done"])
    if pending and not prime and not online():
        print(f"[tick] offline at {now:%H:%M}: {len(pending)} job(s) stay due")
        return 0
    for name, command, keys in pending:
        if prime:
            state["done"].update(dict.fromkeys(keys, today))
            print(f"[tick] {name}: earlier slot(s) today marked done, not run")
            continue
        outcome = settle(state, name, keys, run(name, command, now), today)
        save(state, today)  # after each job, so a crash cannot run a finished one again
        if outcome == "failed":
            notify(f"{name} failed twice. Read logs/cantos/{name}.log")
        else:
            print(f"[tick] {name}: {outcome}")
    save(state, today)
    return 0


def self_test():
    at = lambda h, m: datetime(2030, 1, 7, h, m)  # a Monday
    jobs = [("a", None, ["07:00", "08:00"], ["x"]), ("b", [5, 6], ["07:00"], ["x"]), ("c", [0], ["09:00"], ["x"])]
    assert due(at(6, 59), jobs, {}) == []
    assert due(at(8, 30), jobs, {}) == [("a", ["x"], ["a@07:00", "a@08:00"])], "a backlog is one run"
    assert due(at(8, 30), jobs, {"a@07:00": "2030-01-07"}) == [("a", ["x"], ["a@08:00"])]
    assert due(at(8, 30), jobs, {"a@07:00": "2030-01-06"})[0][2] == ["a@07:00", "a@08:00"], "yesterday does not count"
    assert [j[0] for j in due(at(9, 0), jobs, {})] == ["a", "c"], "weekday filter"
    s = {"done": {}, "retry": {}, "failing": {}}
    assert settle(s, "a", ["a@07:00"], False, "d1") == "retry" and not s["done"], "first failure stays due"
    assert settle(s, "a", ["a@07:00"], False, "d1") == "failed" and s["done"] and s["failing"] == {"a": "d1"}
    assert settle(s, "a", ["a@08:00"], True, "d2") == "ok" and not s["failing"] and not s["retry"]
    print("PASS scheduling logic")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
