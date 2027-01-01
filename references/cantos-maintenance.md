# Cantos Maintenance

Read this when you edit an instruction file, write a gate or a metric, or run an audit.

## Adding a lesson

Generalize the lesson first, then route it with the decision tree in `references/brain-file-architecture.md`. When a session finds a stale line, it fixes or moves that line in the same session.

## Ceilings and imports

- The size ceilings are in `.assistants/cantos/north-star.md`. Meet them by moving tables, stories and detail to files that load on demand. Never remove a gate that must be in context to work.
- An `@` import inside a file that was itself imported may not expand. Keep imports in `CLAUDE.md` only.
- References load on demand, through the "Consult when" column in `registry/index.md`. Files in `.claude/rules/` load by themselves in Claude Code, so never import them.
- After you edit `CLAUDE.md`, a rule or `context/`, run `python3 tools/cantos/sync_agent_rules.py`. After you add or change a named sub-agent, run `python3 tools/cantos/sync_codex_agents.py`. Other harnesses read generated copies (`references/harnesses.md`).

## Archived copies

Never keep a folder named `.claude` or a file named `CLAUDE.md` inside `archives/`. Claude Code can load both as live instructions when a session works near them. Store a skill under `skills/<name>/`, a rule under `rules/`, a brain under `assistants/`, and name the root file `CLAUDE.original.md`.

## Gates, checks and metrics

- Use the rule list in `references/threshold-writing.md` when you design or audit a threshold, a health check or a metric.
- Before you trust a new check, see it fail on the state it must reject and pass on a state you know is healthy.
- A blocking hook must be able to read the condition that its policy depends on. A hook that cannot read it (the model, the kind of task) blocks everyone. Retire that hook instead of working around it.
- Before you loosen a blocking hook, have a second model attack that exact version with commands that the old one blocked. Repeat after each fix until a round finds nothing. Your own test cases cover only the gaps you thought of.

## Audits

| Instrument | When |
| --- | --- |
| `tools/cantos/system_health_check.py --quick` | Each session start, by hook |
| `tools/cantos/system_health_check.py` | Each `/wrap`, and after any move or rename |
| `workflows/cantos/audit_brain_files.md` | One file is near its ceiling or repeats a rule |
| `workflows/cantos/system_audit.md` | About every 90 days |
