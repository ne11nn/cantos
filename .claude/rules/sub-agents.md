# Sub-agent Convention

Before you dispatch a sub-agent, read `references/sub-agent-conventions.md`. To create one, follow `workflows/cantos/create_sub_agent.md`.

- Sub-agents live in `.assistants/<owner>/sub-agents/<name>.md` and have a row in `registry/index.md`. Any assistant may use any sub-agent.
- A named agent has YAML frontmatter and a symlink in `.claude/agents/`. File name, symlink and frontmatter `name` are the same hyphenated word. A file with no frontmatter is a prompt template, so paste its content into the brief.
- The whole brief goes in the spawn call. Use absolute paths, and name the files the sub-agent owns.
- If your harness has no sub-agents, do the passes yourself, one after another.
- When the user corrects a sub-agent's output, fix that sub-agent's file in the same session.
