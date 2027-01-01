# Brain File Architecture

How instruction files (CLAUDE.md, assistant brain files, rules, skills, workflows, references) work in the Cantos system, and how to keep them effective. Cantos is the system expert on this — every assistant defers to Cantos when deciding where a new piece of knowledge belongs.

This doc is grounded in Anthropic's official Claude Code memory guidance (`docs.anthropic.com/en/docs/claude-code/memory`). The key facts there drive every decision below. They hold for any harness that reads `AGENTS.md` too, because every harness delivers instruction files as context. `CLAUDE.md` and `AGENTS.md` are one file here, so a rule is written once (`references/harnesses.md`).

## The four facts that govern everything

1. **Instructions are context, not enforcement.** "CLAUDE.md content is delivered as a user message after the system prompt, not as part of the system prompt itself. Claude reads it and tries to follow it, but there's no guarantee of strict compliance, especially for vague or conflicting instructions." Adding rules makes them visible — it does not make them binding.
2. **Length kills adherence.** "Target under 200 lines per CLAUDE.md file. Longer files consume more context and reduce adherence." The house treats this as a hard ceiling, and it carries a companion byte budget: under roughly 6k tokens (~23KB; estimate chars ÷ 3.8). The line count is gameable by dense lines (a 213-line file can still run ~31KB), so a file that passes on lines but fails on bytes still fails the ceiling. Check both.
3. **Vague rules fail.** "'Use 2-space indentation' works better than 'format code nicely.'" Generic principles ("be careful", "iterate") get skipped. Concrete, verifiable instructions get followed.
4. **Conflicts get resolved arbitrarily.** "If two rules contradict each other, Claude may pick one arbitrarily." Two bullets saying overlapping things produce worse behavior than one well-written rule in the right section.

## Step 0 — Generalize to the class (do this before routing)

The decision tree below routes *where a lesson lives*. It does not ask *whether the lesson is the general principle or just one instance of it*. That question comes first, because routing a narrow fix to its proper home is still a narrow fix.

Before running the routing test on any finding, abstract it:

1. **Name the class.** State the specific incident in one line, then ask: "what is the general category of problem this is one instance of?" ("This Tailwind reset broke because it was un-layered" → the class is "un-layered global CSS silently overrides framework utilities.")
2. **Find the broadest correct fix.** What single change prevents the *entire class* from recurring, not just this instance — a hook that blocks the bad action, a workflow step that makes the right thing automatic, a tool that removes the failure mode, or a prose rule that names the principle? ("Always write resets inside `@layer base`" prevents every instance, not just this file.)
3. **Route the generalized fix, not the episode.** Take the class-level fix into the decision tree below. Never record the specific episode when a wholistic patch to its class is within reach — the episode belongs in the commit message; the principle belongs in the system.

A correction is rarely about the one thing that happened. It is almost always evidence of a class of thing the system lets happen. Patch the class.

## Step 0b — When the user LIKES it, record the derivation, not the artifact

Approval is a capture signal exactly like a correction, and it is the one the system drops — every other trigger in the scan is failure-shaped, so a session that went WELL teaches nothing. The trap here is the mirror of the correction trap: a correction tempts you to record too narrow a fix, while approval tempts you to record the OUTPUT — the value, the phrasing, the layout, the timing curve the user signed off on. A recorded output makes the next session reproduce that artifact, which is correct exactly once and wrong the moment the brief changes.

What gets recorded is the reasoning that produced it:

1. **State the question that was being answered**, not the answer ("what makes a click read as physical?" — not "settle is 120ms").
2. **Record the method that discriminated good from bad** — what was measured, what was compared against what, which alternative was tried and rejected on what evidence. This is the transferable part; it survives a change of brief and the value does not.
3. **Record the value only as a worked example OF that method, carrying its provenance and its scope** ("120ms, derived by X on Y — re-derive for a different ground"). A ratified constant sitting with no derivation beside it is a constant nobody can correct or extend.
4. **Test it before you write it: could a fresh session produce something DIFFERENT and equally good, for a different brief, from this entry alone?** If the entry can only reproduce the same artifact, it is the wrong entry — a result got recorded where a capability belonged.

**Foundational beats surface, always.** When both a method fix and an output fix are available, the method wins: the question asked, the measurement that settles it, and the loop that judges the result all sit underneath the artifact, and a fix there raises every future artifact. Same ordering inside a fix — change the gate before the thing the gate passed.

## The decision tree: where does new knowledge go?

When a session surfaces a lesson (the user gave a correction, the assistant made a mistake, a new pattern emerged), route it with this test before you write. A rule needs an observed behavior behind it, so a guess about what might go wrong gets no entry. Most sessions add nothing.

1. **Does this lesson fit an existing prose section in the brain file?**
   - Yes → edit the prose. Don't add a bullet.
   - The bullet at the bottom of the file reads as trivia. The same lesson woven into the section where the decision actually happens reads as a rule.
   - Example: a worktree-merge lesson belongs in the Pre-Task Gate or `consolidate_worktrees.md` workflow, not in Auto-updates.

2. **Must it never be broken (secrets, accounts, deletion, a document the user owns)?**
   - Write a hook if a script can detect it. Otherwise write one plain sentence with the reason, in the section where the decision happens. Use a numbered gate only when the order of steps matters.
   - Feedback about a whole set gets a gate that fails the set.

3. **Is it a tactical tidbit — a specific library, narrow tool quirk, or environment-specific gotcha?**
   - Yes → `references/gotchas.md` (loaded on demand, not at session start). Skill or workflow if the knowledge is procedural.
   - These don't belong in the brain because they don't fire on every session.

4. **Is it a hard mechanical event ("before every commit", "after each file edit")?**
   - Yes → write a hook. In Claude Code it goes in `.claude/settings.json`; the equivalent in other harnesses is in `references/harnesses.md`. Hooks execute deterministically; brain rules don't.

5. **Is it a multi-step procedure?**
   - Yes → workflow file in `workflows/<assistant>/` or a skill in `.claude/skills/`. Brain bullets can't carry procedures.

6. **Is it a fact about one project (selectors, paths, internal APIs)?**
   - Yes → `projects/<name>/context.md`.

7. **Is it a one-time choice that sets direction?**
   - Yes → `decisions/log.md`.

8. **Does the work need its own context window?**
   - Yes → a sub-agent in `.assistants/<owner>/sub-agents/`.

9. **Does it apply only while certain files are open?**
   - Yes → a rule in `.claude/rules/<name>.md` with `paths:` frontmatter. That scoping is a Claude Code feature, so check `references/harnesses.md` before you rely on it elsewhere.

10. **Is it the story of one debug session?**
    - Yes → the git commit message.

11. **None of the above — genuine cross-cutting principle?**
    - Then and only then: brain file `## Auto-updates`. Use sparingly. Treat it as a last resort.

## Auto-updates is a last resort, not a default

Auto-updates was originally meant for general behavioral rules. In practice it gets used as a chronological log of past incidents — every wrap appends another bullet describing what went wrong this session. This is the failure mode. The docs are explicit that long brain files reduce adherence and that vague bullets get skipped.

Symptoms of an Auto-updates that has rotted into a log:
- Entries describe an episode ("today I discovered X") instead of a principle ("when X, do Y")
- Entries duplicate prose rules already in the file
- Entries are tactical (specific library, specific bug) rather than cross-cutting
- The section has more than ~10 entries
- Entries are sorted by date rather than grouped by topic

When any of these are true, the right move is migration, not appending. Walk each entry through the decision tree above and route it to its proper home.

## When auto-updates IS the right call

A rule belongs in Auto-updates only when ALL of these are true:
- It's a cross-cutting principle that applies across projects and across sections of work
- It doesn't have a natural home in any existing prose section
- It's small enough to express in one sentence as a direct instruction
- It will still apply six months from now
- It doesn't overlap with anything else in the file

If any of those is false, route it through the decision tree.

## Pruning is part of editing

When you add an entry, scan the list for overlaps and merge them. When the section nears 10 entries, audit it.

A clean Auto-updates section after a year of work should have FEWER entries than after a month, not more. The mass of accumulated lessons should be migrating into prose and workflows over time, not piling up in the bullet list.

## Why this matters for the Cantos system

Every assistant's brain file is loaded on every morph. CLAUDE.md is loaded on every session. Every byte spent on a stale bullet is a byte that could have been spent on the current task. The cost is invisible per-bullet and crushing per-session over time.

Cantos's job as system expert: make sure the system stays lean. Audit brain files when patterns suggest rot. Migrate aggressively. Default to prose. Treat Auto-updates as a tax to be paid only when no other vehicle fits.

## Auto-updates Format

The default is: don't add a bullet. Auto-updates is a tax — every entry costs context on every future session. Run the decision tree above first; only a genuine cross-cutting principle with no other home becomes an entry.

Format — one sentence, two lines maximum, date prefix, the rule as a direct instruction:

```
- [YYYY-MM-DD] <general principle — what to do, not the episode that taught it>
```

Not episode narratives ("Today I was debugging..."), not tactical tidbits (those go to `references/gotchas.md`, loaded on demand).

Before adding: run the decision tree; check overlap with existing entries AND prose (edit the existing rule rather than adding); one-sentence direct instruction or it's a workflow/skill; drop it if it won't apply in six months. Pruning: when a section nears 10 entries — collapse near-duplicates, demote tactical entries to gotchas, migrate prose-homed entries, delete the dead. The goal is a tight set of governing principles, not a chronological log.
