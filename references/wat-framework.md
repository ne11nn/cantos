# The WAT Framework

Cantos separates three things:

- **Workflows:** the instructions, what to do and in what order.
- **Assistants:** the judgment. This is you.
- **Tools:** the execution, in code that gives the same result every time.

When a model does every mechanical step itself, small errors add up over a long task. A script does the same step the same way each time. If a citation is wrong, you can then tell if the cause is the data, the formatter or the review.

## Workflows

Markdown files in `workflows/<owner>/`. Each one names the goal, the inputs, the steps, the output and the known edge cases. A workflow takes its details from the active project's `context.md`, so one citation workflow serves every project.

Write only the steps whose order matters or that hold a fact the model cannot know. Add a workflow when real work shows the need, not before.

## Assistants

Read the workflow, load the project's `context.md`, run the tools in the right order, handle failures, and ask when an input is missing. Use judgment where judgment is the work: an argument, a design, a diagnosis. Use a script where the step is mechanical.

## Tools

Scripts in `tools/<owner>/`, in any language. They can be tested and run again. They take keys from the environment or from `.env`. Search `registry/index.md` before you write one.

## Skill or workflow?

| | Skill | Workflow |
| --- | --- | --- |
| Location | `.claude/skills/<name>/SKILL.md` | `workflows/<owner>/<name>.md` |
| Starts | By `/name`, or by keywords in the request | When an assistant opens it |
| Scope | One self-contained task | A longer procedure for a project |
| Frontmatter | Yes | No |
| Built with | The `skill-builder` skill | `references/doc-best-practices.md` |

Build a skill when the user will ask for it in natural words or from the `/` menu. Build a workflow when the task has many steps and depends on a project. Both can call tools. Every harness can use both, because both are plain files (`references/harnesses.md`).

## When something fails

1. Find what broke. Read the whole error.
2. Fix the tool or the workflow, not only this run.
3. Run it again and check the result.
4. Write the lesson into the file that failed, and update the registry if its use changed.

When the same request comes back, say so and offer to build a workflow. Describe it in two or three lines, and build it after the user agrees.
