---
name: resm
description: "Resumes a session that was cut off: /resm, 'resume', 'you got disconnected', 'pick up where you left off', 'continue <saved handoff name>', or the first message after a crash, a dropped connection, a usage limit or an outage. Rebuilds context from the repo and the transcripts, takes the active assistant's identity again, checks every dispatched sub-agent, runs again only what died, and continues the work."
---

## What This Skill Does

Recovers a session that stopped mid-work and continues it. Nothing about the interrupted work lives in your head. It lives on disk, in the transcripts, and in the task list. Never re-do work that already landed.

**`/resm` is the user's signal that the blocker has cleared.** The connection is back, the session limit has reset, the machine is awake. Do not check whether the condition still applies, do not report work as still blocked by it, and do not ask them to come back later. Resume and finish.

**Do not ask the user what you were doing.** Finding that out is the job. Ask only if every step below fails to show it.

## Step 0: Named handoff

If the user names a session ("continue <slug>"), turn the name into kebab-case and look for `handoffs/<slug>.md`, a note that an earlier session may have left. If it exists, it replaces Steps 1 to 4. Read it in full, follow its steps, and move it to `archives/` when the work is done. The transcripts and `.tmp/` of another machine are not on this one, so do not search for them. No such file: go to Step 1.

## Step 1: Rebuild context

Look at these before you change anything:

- **Your own transcript:** `~/.claude/projects/<project-slug>/*.jsonl` in Claude Code, `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl` in Codex, or your harness's own history, newest first. If you know the interrupted session or thread ID, match that. Otherwise check that the working directory and topic match. Grep it for the last user message and the last tool calls to find the exact cut point.
- **Git:** `git status`, `git log --oneline -15`, `git diff --stat`, `git worktree list`.
- **The shared session record:** `context/recent-sessions.md` and `memory/sessions/`, written by every harness that shares this folder.
- **Work in progress:** `ls -t .tmp/` and the session's scratchpad, for plans, briefs and partial output.

**Uncommitted changes may be the interrupted work, or another live session's.** Several sessions can share one checkout. Match each changed file to an edit in the interrupted session's own transcript before you touch, finish or commit it. If the transcript does not show it, it is not yours.

Tell the user in three lines what the task was, what has landed, and what is left. Then continue.

## Step 2: Re-morph

A disconnect loses the morph. Find the active assistant from Step 1 (the transcript's opening, the files touched, the project), load `.assistants/<name>/<name>.md`, and adopt it. If the session was Cantos in Orchestrate mode, stay Cantos.

## Step 3: Triage every sub-agent

No sub-agents were running: go to Step 4. Otherwise find them with your harness's agent list (`ListAgents` in Claude Code) and in its transcripts (Claude Code: `~/.claude/projects/<project-slug>/<session-uuid>/subagents/agent-*.jsonl`). The disk is the truth, not the notification.

| State | Action |
| --- | --- |
| Running | Leave it alone. The time of its last transcript line shows whether it still works. Never put a second agent into its workspace. |
| Finished, report never seen | Read its transcript: match a distinctive string from its task and take the assistant text. The report is usually there in full. |
| Failed or gone | The agent died, but its work may be complete. Grep for the exact strings and files it had to produce. An agent often finishes its edits and dies at the commit step. Confirm that no process still writes to its workspace, then dispatch only the part that is missing (`references/sub-agent-conventions.md`). |

## Step 4: Clean up what the dead session left

- Stop only the servers and tunnels that the dead session started. Its transcript shows which. Check the PID before you kill it.
- Remove a worktree only if it belonged to the dead session, its branch has landed, and it is not locked. A lock means that another session owns it.
- Clear its `.tmp/` scratch for work that is complete. Keep anything for work that is left.
- Run `python3 tools/cantos/system_health_check.py --quick`. Fix a FAIL that the interrupted work caused, and mention any other in one line.

## Step 5: Continue

Finish the outstanding work to the same standard as an uninterrupted session. In the End Report, put the recovery in **What I did**: what was done before the cut, what you recovered, what you ran again, what you stopped.

## Do not

- Run a completed step again because you cannot remember it. Check the disk.
- Reset or discard uncommitted changes to start clean. They are the interrupted work or another session's.
- Push a branch that carries another session's commits (`.assistants/cantos/cantos.md`, Pre-Maintenance Gate item 4).
