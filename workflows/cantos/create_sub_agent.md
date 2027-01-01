# Workflow: Create Sub-agent

**Owner:** Cantos
**Accessible by:** All assistants
**References:** `references/doc-best-practices.md`, `references/sub-agent-conventions.md`
**Objective:** Produce one sub-agent file that can be started and is in the registry.

This is internal tooling, so answer the design questions yourself. Do not interview the user.

---

## What a sub-agent is

A separate process that an assistant starts when a task exceeds one context, splits into parallel parts, or needs a fresh reader. It works inside the scope of its owner. Do not split work by default.

It lives in `.assistants/<owner>/sub-agents/<name>.md`. Any assistant may use it by its path. When the user corrects its output, update its file in the same session.

There are two ways to start one:

| | Named agent | Prompt template |
| --- | --- | --- |
| Frontmatter | `name`, `description`, and optional `tools` and `model` | None |
| Started | By name | Paste the file's content into the task |
| Claude Code | Needs a symlink in `.claude/agents/` | No symlink |
| Codex | Generated copy in `.codex/agents/` | Paste it |
| Other harnesses | Paste the content | Paste it |
| Registry `Symlinked` | `Y` | `N` |

---

## Steps

### Step 1 — Check the registry

Search `registry/index.md` for the task's noun. If an agent already covers the task, extend it.

### Step 2 — Write the file

Start from `.claude/templates/sub-agents/sub_agent_template.md`. State one job, the exact input and output paths, what it must not do, and what it does when an input is missing. Give it only the tools that it needs. Choose the smallest model that can do the job: a small one to collect, a large one to judge.

The file name uses hyphens. For a named agent, the file name, the frontmatter `name` and the symlink are the same word.

### Step 3 — Make it callable

For a named agent, run this from the repo root:

```bash
ln -s ../../.assistants/<owner>/sub-agents/<name>.md .claude/agents/<name>.md
ls -la .claude/agents/<name>.md            # the target must exist
python3 tools/cantos/sync_codex_agents.py  # the Codex copy
```

Without the symlink, Claude Code cannot start it by name. New agents appear in the next session.

### Step 4 — Register it

Add a row under Sub-agents in `registry/index.md`:

```
| <name> | `.assistants/<owner>/sub-agents/<name>.md` | <owner> | <all or one assistant> | <Y/N> |
```

If the owner's brain file has a Sub-agents table, add a row there too.

### Step 5 — Try it once

Start it on a small real input and read its output. If it misread the task, fix the file, not the next brief.

---

## Edge Cases

- **The task does not fit one sentence.** The sub-agent is too broad. Split it or narrow it.
- **The inputs are unclear.** Trace the caller. Which files does it really produce?
- **A rule is vague.** Write each rule so that a reader can check it.
- **Failure is not described.** For each input, say what happens when it is missing or broken.
