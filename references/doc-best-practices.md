# Document Best Practices

Reference this file when drafting any instruction document in the Cantos system — skills, workflows, assistant brain files, sub-agent files, or templates.

Source: [Anthropic Agent Skills Best Practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)

---

## Skill or Workflow

| Aspect | Skills | Workflows |
| --- | --- | --- |
| **Location** | `.claude/skills/[name]/SKILL.md` | `workflows/[assistant]/[name].md` |
| **Invocation** | Via `/slash-command` or auto-detect from keywords | Explicitly loaded by an assistant |
| **Scope** | Single-context tasks | Multi-step procedures, complex operations |
| **Reuse** | Quick invocation across contexts | Parameterized by project context |
| **Frontmatter** | Yes (`name`, `description`) | No |

**When to build a skill:** Task is self-contained, benefits from `/` menu discoverability, or triggers on specific keywords users would naturally say.

**When to build a workflow:** Task is complex, multi-step, parameterized by project context, or referenced repeatedly across assistants.

---

## YAML Frontmatter (skills and named sub-agents)

A skill (`.claude/skills/<name>/SKILL.md`) and a sub-agent that is spawned by name (`.claude/agents/`) must open with YAML frontmatter. The harness reads `name` and `description` from it to decide when to load the file. Workflows, brain files, prose prompt-templates and references are plain markdown, and nothing reads frontmatter there. Named sub-agents also declare `tools` and `model` (`workflows/cantos/create_sub_agent.md`).

```yaml
---
name: lowercase-hyphenated-name
description: What it does and when to use it, in the third person, specific enough to tell it from its neighbours.
---
```

**Name rules:**

- Lowercase letters, numbers, hyphens only
- Max 64 characters
- No vague names: `helper`, `utils`, `tools`

**Description rules:**

- Always third person — "Guides the assistant through..." not "Use this to..."
- Must include: what it does + when to use it
- Aim for about 500 bytes. Claude Code cuts it at 1,536 characters.
- Specific: name the domain, the context, the trigger

**Examples:**

Good:

```yaml
description: Guides the assistant through self-interrogation questions and quality checks before building a sub-agent. Use when any assistant is about to create a new sub-agent file.
```

Bad:

```yaml
description: Helps with sub-agents
```

---

## Conciseness

Context is shared. Every token in an instruction file competes with conversation history, project files, and the user's actual request.

**Default assumption: the model is already smart.** Only add what it doesn't already know.

Add a rule only when you saw the behavior it corrects. State it once, as one plain sentence with its reason, at the place where the decision happens. If you can cut a paragraph and still get the same behavior, cut it.

**Good — concise:**

```markdown
## Check for duplicates
Grep `registry/index.md` for the task's noun. If a sub-agent already covers this task, extend it rather than creating a new file.
```

**Bad — verbose:**

```markdown
## Checking the registry for duplicate sub-agents
Before creating any new sub-agent, it's important to check whether an equivalent sub-agent already exists in the system. The registry is located at `registry/index.md` and contains a list of all sub-agents that have been created. You should open this file and read through the sub-agents section to see if any existing sub-agent covers the same task or a very similar task. If you find one that does, you should extend that sub-agent rather than creating a new one, as this prevents duplication...
```

---

## Degrees of Freedom

Match instruction specificity to how fragile the task is.

| Task type | Use | Example |
| --- | --- | --- |
| Fragile, must be exact | Low freedom — specific steps, exact commands | Database migrations, citation formatting |
| Some variation acceptable | Medium freedom — pseudocode or template with parameters | Report generation, source discovery |
| Many valid approaches | High freedom — principles and heuristics | Code review, argument evaluation |

Don't over-constrain tasks that don't need it. Don't under-constrain tasks that break if done wrong.

---

## Progressive Disclosure

Keep the main file lean. Move detail into sub-files that are loaded only when needed. The filenames in the example below are illustrative and do not ship with the template.

- Main skill or workflow file: overview, quick reference, pointers to sub-files
- Sub-files: complete rules, extended examples, reference material

```markdown
## Advanced formatting rules

For journal articles: see `journal-rules.md`
For webpages: see `webpage-rules.md`
```

Claude reads sub-files only when the task requires them. This keeps token usage low for simple cases.

**Keep references one level deep.** Avoid chaining: `SKILL.md → advanced.md → details.md`. Claude may only partially read nested references. Everything should link directly from the main file.

**File size target:** Keep instruction files under 500 lines. If a file is approaching this, split content into referenced sub-files.

---

## Consistent Terminology

Pick one term for each concept and use it everywhere in the file. Inconsistency causes Claude to treat terms as distinct concepts.

Good — consistent:

- Always "sub-agent", never "subprocess" or "helper agent"
- Always "brain file", never "instruction file" or "config"
- Always "registry", never "index" or "lookup table"

Bad — inconsistent:

- "sub-agent" in one section, "helper" in another, "subprocess" in a third

---

## The Bar, Not the Rounds

State what the finished work must meet, and let the model choose the steps. When a validator script exists, name it and say that the work must pass it. Do not prescribe a number of review rounds. List steps only where the order matters or a step holds a fact the model cannot know.

---

## Examples Pattern

For tasks where output quality depends on format or style, provide concrete input/output pairs — not just descriptions.

```markdown
**Example — source citation:**
Input: Acemoglu, D. (2021). Harms of AI. NBER Working Paper.
Output (MLA 9): Acemoglu, Daron. "Harms of AI." *NBER Working Paper No. 29247*, National Bureau of Economic Research, Sept. 2021, www.nber.org/papers/w29247.
```

Examples outperform rules for style and format tasks.

---

## No Time-Sensitive Information

Don't embed dates or version conditions as primary content. They become wrong and silently mislead.

Bad:

```markdown
Before April 2026, use the old format. After April 2026, use the new one.
```

Good:

```markdown
## Current format
[current approach]

## Old format (deprecated)
[prior approach — for reference only]
```

---

## Depending on another artifact's generated content

When your doc leans on a file that declares itself generated — "Auto-generated from…", "run `--resync` to regenerate", a version string, anything a command rewrites — cite it by the TEST its content must pass, never by a name, a number, or a quoted example. Names and numbering are exactly the parts that change, and nothing errors when they do: the stale citation still reads as authoritative.

Bad:

```markdown
Creative pattern 2 wants a long clause, then a short one.
The conflict is `profile-creative.md` pattern 4.
```

Good:

```markdown
The cascade pattern in the creative profile wants a long clause, then a short one —
cite each pattern by the name it carries in the guide you read THIS session.
Where the two halves conflict, the pass that runs LAST wins.
```

Point at the artifact's own entry point (invoke the skill, follow what it loads) rather than a path you remember, so a move or a rename cannot strand you.

**The same holds for ordinary source, which nothing declares generated and which drifts anyway.** Cite a source location by the NAME the reader can grep (a constant, a function, an error string), never by a bare line number: line numbers drift with every edit above them and nothing re-checks them.

**Read the artifact instead of reasoning from its category — in both directions.** A category name predicts neither volatility nor shape. A "voice/style guide" sounds lexical and turned out to be almost entirely structural (sentence shapes, paragraph moves, opening and closing arcs), which is what made it usable under a rule forbidding word choice; ruling it out unread would have cost a real capability, and confirming it cost one file read. Opening it is cheaper than either mistake.

**Adaptive in one direction only.** Following a generated artifact does not mean inheriting its judgement. Whatever gate governs what you may emit still applies to what that artifact says this session — a regenerated source can grow content your gate forbids, and the gate, not the source, decides what ships.

---

## File Naming

- Descriptive names: `mla-journal-rules.md`, not `doc2.md`
- Lowercase with hyphens: `create-sub-agent.md`, not `CreateSubAgent.md`
- Forward slashes only in paths: `examples/rules.md`, never backslashes

---

## Keeping Files Correct

When a file produces a wrong result, fix the line that caused it in the same session.

---

## Quick Checklist

Before finalizing any instruction document:

- [ ] YAML frontmatter on skills and named sub-agents only, description in the third person
- [ ] Concise — no explanations Claude doesn't need
- [ ] Degrees of freedom match task fragility
- [ ] Terminology consistent throughout
- [ ] References one level deep (no nesting)
- [ ] File under 500 lines, or split into sub-files
- [ ] No time-sensitive content
- [ ] Nothing here tells the model to do what it already does (plan, re-check, think)
- [ ] Examples provided (if output format matters)
