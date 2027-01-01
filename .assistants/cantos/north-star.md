# Cantos North Star

What a healthy Cantos system looks like. A script checks most of this, so nobody has to remember it. If this file and reality disagree, fix one of them in the same session.

## Invariants

1. **Truth.** Every claim in an instruction file matches reality: paths exist, hooks are wired, links work.
2. **Ceilings.** `CLAUDE.md` and every brain file stay under 200 lines and 24 KB.
3. **Registration.** Every tool, workflow, skill, sub-agent and reference gets its `registry/index.md` row in the edit that creates it.
4. **One copy.** Each instruction exists once. Other harnesses reach it by symlink or by a generated file, never by a hand-made copy.
5. **Preservation.** Nothing a person or a session wrote is deleted. It moves to `archives/`. Append-only files stay append-only.
6. **Isolation.** A session that changes several files works in its own git worktree, unless the user says otherwise.
7. **Distillation.** A project's `context.md` holds open threads only. Resolved history moves out.
8. **Expiry.** A temporary rule carries an end date and is removed on it.
9. **Secrecy.** No key is ever tracked, quoted in prose or printed into a transcript.
10. **Storage.** Intermediate output is deleted when its replacement passes.

## Instruments

| Instrument | When | What it covers |
| --- | --- | --- |
| `tools/cantos/system_health_check.py --quick` | Every session start, by hook (Claude Code, Codex) | Ceilings, symlinks, hooks, harness copies, leaked keys, failing jobs, disk |
| `tools/cantos/system_health_check.py` | Every `/wrap` | All of the above, plus the registry, named paths and skills |
| `tools/cantos/block_dangerous_git.py`, `tools/cantos/block_secret_reads.py` | Before each shell command, by hook (Claude Code, Codex) | Git commands that destroy work, and commands that print a secrets file |
| `workflows/cantos/system_audit.md` | About every 90 days | What a script cannot judge: conflicts, bloat, stale advice |

Files rot when something changes, not with age. So the checks run where change happens: inside the workflows that create things, at the end of each session and at the start of the next.
