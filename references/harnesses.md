# Coding Harnesses

Cantos is a folder of markdown and small scripts. The harness is the program that reads it: Claude Code, Codex, Antigravity or another one. You can use one, or several on the same folder, and switch at any time.

**The rule:** each instruction exists once. Every harness reaches that one copy by its own path, through a symlink or a generated file. Nobody edits a second copy.

## What each harness loads

| | Claude Code | Codex | Antigravity (`agy`) |
| --- | --- | --- | --- |
| Main instructions | `CLAUDE.md` | `AGENTS.md` (symlink) | `AGENTS.md` (symlink) |
| Context and cantos brain (the `@` lines in `CLAUDE.md`) | Expands them | `SessionStart` hook runs `tools/cantos/emit_agent_rules.sh` | `.agents/rules/` (generated) |
| Rules in `.claude/rules/` | Loads them | Same hook | `.agents/rules/` (generated) |
| Skills in `.claude/skills/` | Loads them | `.agents/skills` (symlink) | `.agents/skills` (symlink) |
| Named sub-agents | `.claude/agents/` (symlinks) | `.codex/agents/` (generated) | No named set is shipped. Paste the sub-agent's file into the task |
| Hooks | `.claude/settings.json` | `.codex/hooks.json` | `.agents/hooks.json` (session names only) |
| Blocks destructive git and secret reads | Yes | Yes, after you trust the hooks | **No** |
| One prompt, no screen | `claude -p "..."` | `codex exec "..."` | `agy -p "..."` |

### After you edit something

| You edited | Run |
| --- | --- |
| `CLAUDE.md` imports, `.claude/rules/`, `context/`, the cantos brain file | `python3 tools/cantos/sync_agent_rules.py` |
| A sub-agent that has frontmatter | `python3 tools/cantos/sync_codex_agents.py` |
| Anything, to check all of it | `python3 tools/cantos/system_health_check.py` |

## First start

- **Claude Code:** run `claude` in the folder and accept the trust prompt.
- **Codex:** run `codex` in the folder and trust the project. Codex also asks you to review the hooks before it runs them. They load the rules and context, block destructive git commands, and name tmux panes, so read `.codex/hooks.json` and then approve it. Codex asks again when a hook changes. Until you approve, the last section of `CLAUDE.md` tells the model to read those files itself.
- **Antigravity:** run `agy` in the folder and trust it. It reads `AGENTS.md` and `.agents/` by itself. No hook stops a destructive git command here, so keep approval prompts on for shell commands.

## Other harnesses

These read the same folder, according to their own documentation. Cantos has not been tested in them.

| Harness | Instructions | Skills |
| --- | --- | --- |
| OpenCode | `AGENTS.md` | `.claude/skills`, `.agents/skills` |
| GitHub Copilot CLI | `AGENTS.md`, `CLAUDE.md` | `.claude/skills`, `.agents/skills` |
| Cursor / Grok Build | `AGENTS.md` | `.claude/skills`, `.agents/skills` (app) |
| Gemini CLI (Google moved personal accounts to Antigravity. It may still work with an API key or a company licence) | Set `"context": {"fileName": "AGENTS.md"}` in `.gemini/settings.json` | Not checked |

For any other tool, point its instructions setting at `AGENTS.md`. The `@` lines at the end of that file may stay as plain text. The line above them tells the model to open those files.

Expect these gaps, and nothing breaks without them:

- **No hooks:** nothing blocks a destructive command, and the health check does not run at the start. Run it by hand.
- **No sub-agents:** the assistant does the parts one after another.
- **No slash commands:** say "run the wrap skill" in place of `/wrap`.

## One memory for all of them

Each harness keeps its own private history. Cantos adds a shared one:

1. At the end of a task, the assistant runs `python3 tools/cantos/session_log.py add ...`. It writes one small file in `memory/sessions/`.
2. The script rebuilds `context/recent-sessions.md`, which every harness loads at its next start.

So you can begin in Codex and continue in Claude Code. One file per session also means that two machines do not conflict in git. These files describe your work, so they belong in your private copy only.

## Sessions that talk to each other (optional)

Sessions in tmux can message each other with [tmux-bridge-mcp](https://github.com/howardpen9/tmux-bridge), a separate MIT project. `tools/cantos/tmux_bridge_mcp_wrap.py` starts it and keeps each pane's name equal to the session's `/rename` title. It uses an installed `tmux-bridge-mcp`, or `npx` if there is none.

```bash
# Claude Code
claude mcp add --scope user tmux-bridge -- python3 "$PWD/tools/cantos/tmux_bridge_mcp_wrap.py"
# Codex
codex mcp add tmux-bridge -- python3 "$PWD/tools/cantos/tmux_bridge_mcp_wrap.py"
```

Codex removes most environment variables from an MCP server, so add this to its entry in `~/.codex/config.toml`, or messages arrive from "unknown":

```toml
[mcp_servers.tmux-bridge]
env_vars = ["TMUX", "TMUX_PANE"]
```

For Antigravity, see `agy mcp add --help`. How sessions use it: `.claude/rules/tmux-bridge.md`.

## Connectors and keys

An MCP connector (Gmail, Calendar, Notion) belongs to the harness where you set it up. If you move to another harness, connect it there too, and note it in `context/work.md`.

## Problems

| Symptom | Cause and fix |
| --- | --- |
| Codex does not know who you are | Codex ignores `.codex/` until you trust the folder, and it skips each hook until you approve it. Start `codex` in the folder once, accept both, and check with `/hooks`. Until then it must open the files itself, and the git and secrets guards are off. For scripts, `codex exec --trust` trusts the folder |
| Antigravity follows an old rule | `.agents/rules/` is stale. Run `sync_agent_rules.py` |
| `AGENTS.md` contains only the text `CLAUDE.md` | Git on Windows wrote the symlink as a file. Turn on Developer Mode, run `git config core.symlinks true`, and clone again. WSL also works |
| A skill does not appear | Its folder name and the `name` in `SKILL.md` must match. Start a new session after you add one |
