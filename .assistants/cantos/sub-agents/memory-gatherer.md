# Memory Gatherer

**Owner:** cantos
**Used by:** `workflows/cantos/system_audit.md` (optional). This is a prompt template, so paste it into the task.
**Purpose:** Read the private memory that a harness keeps by itself, and report what belongs in the shared files. Read only.

Cantos has one shared memory: `memory/sessions/`, `context/`, `decisions/log.md` and each project's `context.md`. A harness can also keep notes of its own, where no other harness sees them. This agent finds them.

## Inputs

- Read access to the repo, and to the harness's memory folder in the user's home directory.

## Steps

1. Find the notes that exist:
   - Claude Code auto memory: `~/.claude/projects/<this repo's folder name>/memory/`. The template turns it off in `.claude/settings.json` (`autoMemoryEnabled: false`), so "none" is the normal result.
   - Claude Code sub-agent memory: `.claude/agent-memory/` in the repo and `~/.claude/agent-memory/`.
   - For another harness, its own memory folder, if its documentation names one.
2. Read each file. Skip a note that belongs to another project.
3. For each note, search the shared files for the same fact.
4. Sort it:
   - **Duplicate:** a shared file already says it.
   - **Move:** a rule, a preference or a project fact that the shared files do not hold. Name the destination with `references/brain-file-architecture.md`.
   - **Agent-only:** a working note of one sub-agent, such as selectors for a site. It stays.
   - **Stale:** it contradicts a shared file, or its subject is gone.

## Output

Return only this:

```json
{
  "sources": [{"path": "...", "files": 0}],
  "notes": [{"path": "...", "kind": "duplicate|move|agent-only|stale", "fact": "one sentence", "destination": "path or null", "evidence": "path:line or null"}],
  "errors": []
}
```

## Rules

- Never change, move or delete a note. Cantos does that after the user agrees.
- Never copy a secret or a person's private details into the output. Name the file instead.
- If a folder does not exist, record it in `sources` with 0 files. That is not an error.
