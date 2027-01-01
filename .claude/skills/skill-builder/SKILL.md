---
name: skill-builder
description: Use when creating a new skill, or optimizing or auditing an existing skill in this repo. Holds the Cantos house rules for skills.
---

# Skill Builder

House rules for skills in this repo. `references/doc-best-practices.md` covers how to write any instruction file.

## Before you write

- Read the skill first if it exists. Search `.claude/skills/`, `archives/` and `registry/index.md` for the domain, and extend a near match before you make a new skill.
- Draft from the request and the repo. Ask the user only what they do not decide, together in one round.
- A skill is knowledge or craft that loads on a trigger. A fixed procedure that one assistant runs is a workflow (`references/doc-best-practices.md`).

## Write

- **One canonical copy** in `.claude/skills/<name>/SKILL.md`, with `name` equal to the folder. Claude Code reads it there. Codex, Antigravity and other harnesses read the same file through the `.agents/skills` symlink, so write for any strong model and never fork a skill per harness.
- **Harness-only tools get a fallback.** If a step needs sub-agents, hooks or a question tool that one harness has, add one line for the others ("if your harness has no sub-agents, do the passes one after another").
- **Description:** what it does, and the phrases that should start it. It loads in every session. Aim for 260 characters, with the "not for" part before the triggers, because a harness with many skills can cut long descriptions in its session list. Everyday words such as "compare" or "which option" start a skill when nobody wants it. Put the phrases that only this job uses.
- **Content:** facts, rulings, taste, paths, exact commands and the bar that the result must meet. Leave out what the model already does. State a goal and its limits, and use numbered steps only where the order matters.
- **Supporting files** hold detail that only some runs need. Name each one in `SKILL.md` and say when to read it.
- **`disable-model-invocation: true`** only when the user alone may start the skill. In Claude Code it also stops workflows and sub-agents from loading it.
- Set another frontmatter field only when the skill needs it. For the current fields, read `https://code.claude.com/docs/en/skills`.
- Keys go in environment variables, never in a skill file.
- **Add the `registry/index.md` row in the same edit.** Skills are not listed in `CLAUDE.md`.

## Audit

- **Before you add a ban, grep the whole skill for a rule that prescribes the same thing.** The prescription usually sits in a more specific file and wins every run. Example: a writing skill banned em dash overuse in its base guide, while its casual voice guide taught em dash asides.
- Open every path, command and tool that the skill names. Remove what no longer exists.
- Look for two rules that conflict, a rule stated twice, and incident stories that can move to an on-demand file.
- Confirm that it loads: say a trigger phrase, then a near miss that should not start it.

For evals, benchmarks and trigger tests, use Anthropic's `skill-creator` plugin skill if the session has it.
