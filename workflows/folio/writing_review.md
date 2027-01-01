# Workflow: Writing Review

**Owner:** folio
**Purpose:** Review a draft against its criteria, fix it on a copy, and give the user the list of changes and the clean text.

## Inputs

- **The draft:** a file, a document or pasted text. If it is missing, say so.
- **The criteria:** the assignment, the rubric, model answers, or what the user named.
- **The tone:** `professional` keeps the formal register that a rubric needs, and `casual` is conversational. Infer it from the piece if the user did not say.

## Steps

1. **Read the draft, the rubric and any model answers.** If you do not know what a criterion means in practice, start one `writing-researcher` per unknown criterion. It writes a short brief to `.tmp/research-<slug>.md`.
2. **Write one numbered list of issues.** Each has the quote, the problem and the fix. Put first what costs the most marks or meaning.
3. **Get one fresh reader.** For work with a rubric, start `rubric-critic` (`.assistants/cantos/sub-agents/rubric-critic.md`) on the whole draft. Give it the draft and the criteria, not your own list. Add what it found. Run it again only if the fixes change the argument or the evidence.
4. **Work on a copy.** Never edit the user's own file unless they ask for it. Keep every citation, fact and figure exact.
5. **Remove AI tells** with `references/signs-of-ai-writing.md`. If the user has a voice profile, use the `write-like-me` skill for the sentences that you rewrite. Leave quotes, citations and facts alone.
6. **Deliver** the numbered "old → new" list, then the clean text with no markup. Say which criterion each change serves, give the word count before and after against the limit, and name any criterion that is still weak and why. If the user will type the text into another place, use the `localdisplay` skill.

**Detector scan.** The `ai-detect` skill sends the draft to a third party and needs a login. Use it only when the user asks for it on this draft.

## The long version

For a long draft with several criteria, or when the user asks for a full loop, use the folio agents in rounds:

1. Copy the draft to `.tmp/draft_original.md` and work on a second copy.
2. Start one `writing-researcher` per criterion, in parallel.
3. Start `writing-reviewer` with the copy, the research briefs, the criteria and the round number N. It writes `.tmp/writing-review-<N>.md`, whose first line is `STATUS: APPROVED` or `STATUS: CHANGES_NEEDED`.
4. If changes are needed, start `writing-executor` with that file. It edits the copy and writes `.tmp/execution-status-<N>.md`.
5. Repeat steps 3 and 4, at most five rounds. Then continue with step 5 of the short version. Report fixes that were not applied.

If your harness has no sub-agents, do the passes yourself, one after another.
