---
name: wrap
description: 'Use when ending a session, when the session''s task is done and verified, or on "session end", "wrap up", "update files". Two modes: "/wrap" commits, pushes and tests the session''s branch so it is ready to merge; "/wrap full" also merges it to main and removes the worktree. Turns the session''s lessons into permanent fixes, records the session, then stops its background work.'
---

# Wrap

The wrap ends a session. It turns what the session learned into permanent fixes, commits the work, and leaves nothing running. It is the self-improvement loop of Cantos: the other files get better because this step runs.

- **`/wrap`** prepares. The session's branch ends tested, pushed and ready to merge.
- **`/wrap full`** also merges the branch to `main` and removes the worktree.
- A session that worked on `main` directly does the same steps in both modes and skips step 7.

Wrap when the work is done, reviewed and approved, never as a mid-session checkpoint. The user starts it. If `CLAUDE.md` has an auto-wrap section, that section says when you start it yourself and which mode to use. In both cases, a merge that deploys a live site needs the user's yes in that session.

Size the wrap to the session. With nothing to record, skip steps 2 to 4, do the rest, and say that there was nothing to record. Do not write a lesson to fill the space.

The scope is the whole session: the user's corrections, your own work, and the work and reports of every sub-agent. After a compaction, review the summary too. Trust the disk over memory: check a claimed state with `grep`, `git log` or `ls` before you record it.

## 1. Health check

Run `python3 tools/cantos/system_health_check.py` from the main checkout. From a worktree, call the main checkout's copy by absolute path (`git worktree list` names it on its first line). A branch holds an old registry, so its copy can report files that `main` already registered.

- Fix a FAIL or WARN that this session caused, and any FAIL on a file this session touched, before the commit. If the state is right and the check is wrong, fix the check and say why in the commit message.
- Give any other FAIL one line in the report with its likely owner, and finish the wrap. Do not edit another session's uncommitted file to clear a check.
- Act on a leaked key or token at once, whoever caused it. It needs rotation, even if the commit was never pushed.

## 2. Review the session

Look for these signals. Step 3 decides where each one goes.

- **The brain-update queue.** If `.tmp/brain-update-queue.md` exists (a session or a hook of your own may write it), take each unprocessed entry through step 3. Move it to `## Applied` or `## Discarded` in that file with a one-line reason. Every wrap empties the unprocessed part.
- **"What I learned" notes in this session's End Reports** (`.claude/rules/end-report.md`). End Reports do not edit instruction files, so the lessons wait for this step. Take them in order, and land or drop each one.
- **Corrections and preferences.** The user said "don't", "always", "instead" or "from now on", or pushed the same style or approach more than once without stating a rule.
- **Things the user should not have had to ask for.** A request to clean, sort or fix output is a correction of the tool or workflow that made it. Fix that tool or workflow. This is the signal most often missed.
- **Errors the user did not see.** A wrong assumption, a retry loop, a blocked hook, a sub-agent that left its brief. Find what would have prevented it.
- **Approvals and wins.** The user picked a variant, said "that's it", or stopped iterating. Record how the good version was made, never the output itself.
- **Workflow gaps.** A step was missing or wrong, and you improvised.
- **New tools, workflows, skills and sub-agents.** Each needs a `registry/index.md` row.
- **Scripts and data that live only in a scratchpad or temp folder.** The next session will not have it. If a later session needs a script again, move it to `tools/<assistant>/`, find its root from `__file__`, and run it once from there. Then grep the repo for the old path.
- **Decisions** that affect the system, the user's priorities or later sessions. Routine task completions are not decisions.
- **Reference docs that were wrong**, including a true conclusion that rests on a false reason.
- **Open project threads** that the next session on a project would lose time without.

## 3. Route and edit

**First lift each finding from the incident to its class.** Name the general problem that this incident is one case of. Find the broadest correct fix that stops the whole class: a gate, a workflow step, a tool change, or one principle in prose. Route that fix, not the episode (`references/brain-file-architecture.md`, Step 0).

Then ask, in order:

1. **Does it change prose that already exists?** Edit that prose in place. Most lessons end here.
2. **Must it block an action?** Write a `## <Name> (Non-Negotiable)` section with a numbered checklist. A gate stops a mistake, a bullet does not.
3. **Is it tactical, procedural or mechanical?** Use the table.

| Kind of lesson | Home |
| --- | --- |
| A library, tool or environment quirk that recurs across projects | `references/gotchas.md` |
| A fact about one project | `projects/<name>/context.md` |
| A procedure with several steps | `workflows/<assistant>/<name>.md` |
| Craft or knowledge that loads on a trigger | a skill in `.claude/skills/` |
| Something that must happen at a fixed event (each commit, each file edit) | a hook (`references/harnesses.md` says what each harness supports) |
| A fact about how the user works | `context/me.md` |
| One assistant's behavior, with no better home | that brain file's `## Auto-updates`, as the last resort |

Each edit meets this bar:

- It records the general fix. The episode goes in the commit message.
- It sits where the decision happens, in the rule that already exists. Before you add text, grep the target file and its references for a rule that covers it.
- If a script can check it, add the check to `tools/cantos/system_health_check.py`. A check holds better than prose.
- **If the mistake came back despite a rule, sharpen that rule, move it or gate it. Do not add a second one.** If one cause has several logged entries, replace them all with one rule. This is how the wrap stops writing the same lesson every week.
- It is a direct instruction that a reader can tell is met or broken, and it would have changed what happened this session.
- If it says that the content is in another file, grep that file before you commit.

Formats:

- **Decisions:** append to `decisions/log.md` and never edit a past entry: `[YYYY-MM-DD] DECISION: ... | REASONING: ... | CONTEXT: ...`
- **Registry:** copy the format of the table that the row joins.
- **Gotchas:** a section headed with the library or tool. Search the headings for the noun and one synonym first, and edit the entry you find.
- **Auto-updates:** `- [YYYY-MM-DD] <one or two sentences, as a direct instruction>` (`references/brain-file-architecture.md`).
- **This skill:** if the wrap itself went wrong, fix it here or in `landing.md` in the same wrap.

**Active Issues.** For each project the session touched, bring `## Active Issues` in `projects/<name>/context.md` up to date (`references/project-memory.md`):

- Add open threads, update their status, and remove resolved ones. First move a lasting lesson to Technical notes or `references/gotchas.md`, and a decision to the log.
- The block holds open threads only. A story of finished work does not belong there, and Next Steps stay in their own section. If more than about 10 live threads remain, tell the user.
- **Check again any entry about an outside system or an absence before you carry it forward**: an email not sent, a deploy live, a reply awaited, a quota spent. Nothing on disk changes when the outside world does, so run the one call that settles it.
- A timer that lives only in the session dies with it. Write each pending check into Active Issues with its date and exact command.

## 4. Prune what you touched

A healthy system has fewer Auto-updates entries each month, because lessons move into prose, workflows and references.

- **A brain file near 200 lines, more than about 10 Auto-updates entries, or duplicate rules:** run `workflows/cantos/audit_brain_files.md`.
- **A file you trimmed or moved text out of:** run `python3 .claude/skills/wrap/complement_proof.py <file>`. It lists each sentence of the last commit that no longer exists anywhere live. Each one needs a destination, or must be one that you rewrote or dropped on purpose.
- **Before you archive a reference, workflow or skill as unused:** `python3 tools/cantos/file_usage_audit.py` shows how often it was read. A short date range is not proof of no use.
- Outdated material moves to `archives/`. Nothing that the user or a session wrote is deleted.

## 5. Housekeeping

1. **Purge old `.tmp/` files** from the repo root: `mkdir -p .tmp && find .tmp \( -type f -o -type l \) ! -name brain-update-queue.md -mmin +20160 -delete`. That is 14 days.
2. **Stop what this session started.** Kill by explicit PID, never by name.
   - Dev servers: `lsof -nP -iTCP -sTCP:LISTEN`, or `ss -ltnp` on a Linux machine without `lsof`.
   - Tunnels and headless browsers: `ps -eo pid,args | grep -E 'cloudflared|ms-playwright' | grep -v grep`. An open tunnel keeps a private page public. A browser can run without a port.
3. **Leave the rest running:** anything you did not start, and any page the user still uses, such as a `/localdisplay` page. Name that page in the report. Give the user the PIDs of processes that look orphaned, and do not kill them yourself.

## 6. Commit and push

**If this session used a worktree, read `.claude/skills/wrap/landing.md` now.** It says where these commits go and in what order.

1. **Record the session first**, so that its files travel with this commit: `python3 tools/cantos/session_log.py add --tool <claude|codex|antigravity> --model <model> --assistant <name> --did "<one line>" --open "<one line or none>"`. Every harness reads the same log, so the next session knows what happened, in any tool. Commit the untracked `memory/sessions/*.md` files with it.
2. **If a sub-agent file or its `.claude/agents/` link changed** and you also use Codex, run `python3 tools/cantos/sync_codex_agents.py`.
3. **If the wrap edited files, run the health check again.** It must show no new FAIL or WARN compared with step 1.
4. **Check what you will stage.** Run `git status --short -- <paths>`. For each file that was already changed when the session began, run `git diff HEAD -- <path>` and confirm that every hunk is yours. If a hunk belongs to another session, leave the file uncommitted and tell the user.
5. **Commit by explicit path:** `git add <new files>`, then `git commit <path1> <path2> ... -m ...` in one sequence. Never use `git add -A`, `-u` or `.`, or a bare `git commit`, which takes whatever another session staged. If this session finished a plan in `docs/plans/`, move it to `archives/plans/` in this commit.

   ```
   wrap: <assistant> session <YYYY-MM-DD>

   - <file>: <what changed>
   ```
6. **Check the commit before you push:** `git show --stat HEAD` must list exactly your files. If a foreign file came along: `git reset --soft HEAD~1`, `git restore --staged <that path>`, and commit again.
7. **Push**, if the repo has a remote. Without one, the commit is the record. First look at `git log --oneline origin/main..main`. If it shows another session's commits, do not publish them: use the route in `landing.md` step 5. If the push is refused: `git pull --rebase --autostash origin main`, then push again. Afterwards that log must be empty.

## 7. Land the worktree

Only for a session that used a worktree. `landing.md` holds the readiness test, the push and merge notes for both modes, and the merge and clean-up for `/wrap full`. Touch only this session's worktree and branch. A branch with a failing test is never merged and never reported as ready.

## 8. Stop background work

Claude Code opens a prompt when it exits with a live background task, and the user should not have to answer it. Other harnesses may leave the process running. Do this step last, because the steps above start background work too.

1. In Claude Code, run `python3 .claude/skills/wrap/session_bg_tasks.py`. It reads the session's own transcript, so it also finds tasks from before a compaction. In another harness, stop your own running commands and PIDs, check that they ended, and go to step 9.
2. Stop each item with `TaskStop`, unless one of these applies:
   - **The wrap needs its result.** Wait for it. If it cannot finish, stop it and report the result as missing.
   - **It must outlive the session**, such as a long batch. Start it again detached (`nohup <cmd> > <log> 2>&1 & disown`), confirm that the new PID is alive, then stop the tracked copy. Report the PID, the log and the kill command.
3. Run the script again just before the report. It must print `0 open`. Report by ID anything that is still listed, with the reason.

## 9. Report

Use the End Report format (`.claude/rules/end-report.md`). Say what changed on disk, one line for each file, what you pruned or moved, and the commit. For a worktree, add what `landing.md` step 7 asks for. Name only the health-check items that need the user. Say what still runs, with its PID and log.

**The last line of the message is exactly `WRAP COMPLETE, SAFE TO EXIT.`**, in both modes, after everything else. Print it only when the wrap finished and step 8 left nothing open. If the wrap is blocked or unfinished, leave the line out and say what is left.
