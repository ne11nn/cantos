---
name: writing-plans
description: "Writes an implementation plan for a multi-step build before the code: files, interfaces, tasks and the test that proves each one. Use when the user says 'superplan' or asks for a written plan. Not for work you can simply do."
---

# Writing Plans

A plan is the set of decisions the implementer cannot make alone: which files, which names and signatures, which values from the spec, and which test proves each task. Write it for an engineer who has never seen this codebase or this spec. If the plan is longer than the code it describes, it has written the code instead.

Save it to `docs/plans/YYYY-MM-DD-<feature>.md`. If the spec covers independent subsystems, write one plan for each.

## Structure

**Header:** goal in one sentence, approach in two or three, tech stack, path to the spec.

**Global constraints:** the spec's project-wide requirements, one line each, with exact values copied from it (version floors, naming and copy rules, platform limits).

**Review focus:** up to five inputs or failure modes that the spec implies, that are most likely to bite a real user, most likely first. Add a test for each one to the task that owns the code.

**File map:** each file to create or change, with its one responsibility. Follow the codebase's own patterns.

**Tasks:** each is the smallest piece with its own test and something a reviewer could reject alone. Setup and docs belong inside the task that needs them. A task holds:

- Files to create, modify and test, with exact paths.
- Interfaces: what it uses from earlier tasks and what later tasks rely on, as exact signatures.
- Steps as `- [ ]` checkboxes: write the test with its real assertions, run it and see the expected failure, implement the signature, run it and see it pass, commit. Give each command with the output to expect.

Write a function body only for an algorithm that the signature and tests do not settle, or for copy the spec fixes. A line that decides nothing ("TBD", "handle edge cases") is a gap.

## Before you hand it over

Check that every requirement in the spec has a task, and that names and types match between tasks. Then give the user the path and a short summary. If they already told you to build it, build it. If not, ask once for approval of the plan.

<!-- Condensed from superpowers 7.0.2 `writing-plans`, (c) 2025 Jesse Vincent, MIT License: github.com/obra/superpowers. License text: LICENSE in this folder. -->
