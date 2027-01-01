---
name: ai-detect
description: |
  Scans a draft in GPTZero, saves the score and the flagged sentences with their reasons,
  and gives the user a suggested fix for each flag as an old → new list. Opt-in: it uploads
  the draft to gptzero.me, so it runs only with the user's consent for that draft. A local
  manual check exists for when the user declines. Never edits the draft.
allowed-tools: Bash, Read, Write, Edit, Agent
---

# Skill: ai-detect

Invocation: `/ai-detect <file-path>`

One agent does the whole scan. Tone and idea outrank the score, and a flag alone is not evidence: detectors also flag sentences that a person wrote.

## Privacy and Consent (Non-Negotiable)

This skill **uploads the full draft text to a third-party website (`gptzero.me`)** and needs the user's own **GPTZero login**. Before any upload:

1. Say plainly that the scan sends the draft's text to GPTZero, an external service, and needs the user to be signed in there.
2. Ask the user to confirm the scan of **this specific draft**. It is opt-in and never runs by default.
3. **Never scan sensitive, confidential or private text** (personal records, unpublished or embargoed work, client or third-party material) without an explicit yes for that exact text. When in doubt, ask.
4. If the user declines, upload nothing. Use the manual check below.

### Manual check (no upload)

1. Read the draft against `references/signs-of-ai-writing.md` and flag each passage that matches a catalogued pattern.
2. Suggest a fix for each one, as in step 5 below. If the user asks for a rewrite, use the `write-like-me` skill.

## Steps

Run these only after the user said yes to this draft.

1. **Prepare the text.** Read the file and strip markdown, headers and every assistant note, because notes draw false flags.
2. **Scan it at `gptzero.me`** (Dashboard → Detect, "Deep Analysis" or "Advanced Analysis" if it is shown). Use a headed browser through the `playwright-cli` skill, on a machine with a display. If there is no display, say so and give the user the clean text to paste in. If GPTZero is not signed in, ask the user to sign in and wait. Results take up to about a minute.
3. **Save to a temp file:** the overall score, each AI-flagged sentence with its probability and reason tags, and the human-rated sentences at 10% AI probability or more.
4. **Read `references/signs-of-ai-writing.md`** and name the pattern behind each flag. For a long list of flags, the `ai-pattern-analyzer` sub-agent (`.assistants/folio/sub-agents/ai-pattern-analyzer.md`) can do this step. Give it the temp file, the project root and an output path.
5. **Give the user the score and the flagged sentences with a suggested fix for each,** as a numbered old → new list. Keep citations, figures and the sentence's job in the paragraph exact, and say where a fix would cost tone. Report the word count if the piece has a limit.

Do not edit the user's file. Propose a new pattern for `references/signs-of-ai-writing.md` at `/wrap` only when it recurs across pieces.
