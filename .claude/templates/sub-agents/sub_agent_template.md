<!-- To spawn it by name, put YAML frontmatter first (name, description, optional tools and model) and add the symlink: workflows/cantos/create_sub_agent.md. A prose prompt-template has no frontmatter. Delete any section below that would be empty. -->

# <Sub-agent Name>

**Owner:** <assistant name>
**Invoked by:** <workflow or assistant that spawns this>
**Purpose:** <one sentence — single task, no "and also">

---

## Inputs

- `<exact file path>` — <format and what it contains>
- `<exact file path>` — <format and what it contains>

## Output

`<exact file path>` — <structure of the file, or "None — reasoning only.">

---

## Rules

This sub-agent operates under the following rules:

1. <specific, checkable rule>
2. <specific, checkable rule>

## Does Not

- <explicit out-of-scope item>
- <explicit out-of-scope item>

---

## Done When

- <the bar the output must meet, and the validator to run if one exists>
<!-- Add numbered steps only where the order matters or a step holds a fact the model cannot know. -->

---

## Failure Handling

- <failure mode> — <what to do>
- <failure mode> — <what to do>
