# System Architecture

How the Cantos system is built. `CLAUDE.md` holds the rules, and this file is the map.

## The design in six facts

1. **One instruction file for every harness.** `AGENTS.md` is a symlink to `CLAUDE.md`. Claude Code, Codex, Antigravity and other tools read the same rules, skills and memory. How each one loads them: `references/harnesses.md`.
2. **One orchestrator.** Cantos reads each request and hands it to the assistant that owns the domain.
3. **Little loads at the start.** `CLAUDE.md`, the rules, the user's context and the recent sessions load every time. Everything else loads when it is needed.
4. **Each instruction exists once.** Other files point to it.
5. **Every harness shares one memory.** A session in one tool can see what a session in another tool did.
6. **Scripts check the files.** `tools/cantos/system_health_check.py` finds broken paths, missing registry rows and stale copies, so nobody has to remember them.

## Orchestrator and assistants

Cantos works in two modes.

- **Morph** for one domain. The session becomes that assistant until it ends.
- **Orchestrate** for several domains that can run in parallel. Cantos stays active, starts an assistant per stream, and combines the results.

| Assistant | Role |
| --- | --- |
| cantos | Routes requests and maintains the instruction files |
| folio | Research, arguments, drafts, citations, writing in the user's voice |
| lyren | Email, calendar, tasks and admin through connectors. Drafts first |
| pylon | Web apps, sites, games, extensions, deployments |

Brain files are at `.assistants/<name>/<name>.md`. An assistant handles its whole domain. When a task is too large for one context, it starts its own sub-agents. To add an assistant, follow `workflows/cantos/create_assistant.md`.

## Where things live

| What | Location | Loads |
| --- | --- | --- |
| Rules for everyone | `CLAUDE.md`, `.claude/rules/` | Every session |
| User profile and work context | `context/me.md`, `context/work.md` | Every session |
| Recent sessions | `context/recent-sessions.md` | Every session |
| Assistant brains | `.assistants/<name>/<name>.md` | On morph |
| Skills | `.claude/skills/<name>/SKILL.md` | On `/name` or keywords |
| Workflows | `workflows/<owner>/` | When a task matches |
| Sub-agents | `.assistants/<owner>/sub-agents/` | When started |
| Tools | `tools/<owner>/` | When run |
| References | `references/` | On demand, by the "Consult when" column |
| Templates | `.claude/templates/` | When a file is made from one |
| Index of all of these | `registry/index.md` | Searched, not read whole |

All of them are shared. Any assistant may use another's tool, workflow or sub-agent. Search the registry before you build something, and add a row in the same edit when you do.

A skill is self-contained, and a keyword or a slash command starts it. A workflow is a longer procedure that takes its details from a project's `context.md`. See `references/wat-framework.md`.

## Memory

- **Sessions.** At the end of a task, `tools/cantos/session_log.py` writes one entry to `memory/sessions/` and refreshes `context/recent-sessions.md`. Any harness can read it.
- **Projects.** `projects/<name>/context.md` holds the state of a project. Its `## Active Issues` block lists the open threads (`references/project-memory.md`).
- **Decisions.** `decisions/log.md` is append-only, and the latest entry wins.
- **Lessons.** `/wrap` puts each lesson in the file where the next session will meet it (`references/brain-file-architecture.md`).

## Projects

Projects live in `projects/<name>/`. A writing project tracks a thesis and sources, and an engineering project tracks a stack and ports, so only `context.md` is fixed. Read it first. Never write one project's output into another's folder.

## Browser work

`.claude/skills/playwright-cli/SKILL.md` explains the commands. `.assistants/cantos/sub-agents/browser-agent.md` is a sub-agent that uses them for any assistant. Search the web first, and use a browser only when a page needs interaction. Session files go to `.playwright-cli/`, which git ignores.

## File conventions

- `.env` holds keys. It is never committed, and no key appears anywhere else.
- `.tmp/` holds intermediate output that a command can make again.
- `archives/` holds retired material. Nothing that a person wrote is deleted.

## A living system

Each session leaves the system a little better. When something breaks, fix the cause and the file that allowed it. When the user corrects you, update the right file in the same session. When a request comes back a third time, offer to make it a workflow or a skill. Make small corrections silently, and tell the user before you change how the system behaves.
