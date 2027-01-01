# Audit Brain Files

Audit an instruction file (`CLAUDE.md`, a brain file, a rule, a reference) and move what does not belong there. `references/brain-file-architecture.md` holds the reasons and the decision tree.

## Triggers

- The file nears 200 lines or its byte ceiling (`.assistants/cantos/north-star.md`).
- Two rules say the same thing, in the file or across files that load together.
- Entries tell the story of one incident instead of giving a rule.
- An Auto-updates section has more than about ten entries.
- A pattern recurs across sessions and no rule or hook covers it.
- The user says "rules pile up", "this isn't working" or "it wasn't invoked".

If a skill did not fire, audit that skill's description. If a hook did not fire, audit the hook settings of your harness (`references/harnesses.md`).

## Scope

One file, or the whole system when the user asks for it: `CLAUDE.md`, `.assistants/cantos/cantos.md`, then each assistant in turn.

## Steps

1. Read the target file in full, and the rules that load with it (`.claude/rules/*.md`). Note its lines and bytes.
2. Sort each rule with the decision tree in `references/brain-file-architecture.md`.
3. Write it into its new home first, then remove it from the old one. Read the destination again with the new text in it. If the text went to a reference, name that path in the brain file.
4. Retired text goes to `archives/`.
5. Read the file from top to bottom as a new reader. Each rule sits where its decision happens, and no two sections overlap.
6. Check that nothing was lost. Run `python3 .claude/skills/wrap/complement_proof.py <file>`. It lists the sentences that no longer appear anywhere. Move each one to its home, or say which rewrite replaced it.
7. Run `python3 tools/cantos/sync_agent_rules.py` if you changed `CLAUDE.md`, a rule or the cantos brain.
8. Commit only the files that this audit touched, one commit per audited file: `refactor(<assistant>): <what moved>`.

If a rule contradicts other text, ask the user which one is current.

## Report

Say which files you audited, the change in size, where each rule went, and any follow-up.
