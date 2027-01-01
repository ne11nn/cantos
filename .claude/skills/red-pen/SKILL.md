---
name: red-pen
description: "Audit of finished work against a rubric the user supplies, by several independent reviewers and models, returned as a numbered board to tick. Not for a plain 'check this draft' (the writing_review workflow). Triggers: '/red-pen <links>', 'red pen this', 'audit this against the rubric'."
---

# Red pen

Takes links plus a standard, and returns a reviewable, numbered punch list.

The user gives one or more **links** (a document, a Notion page, a Drive file, a web page, a local path) and a
**rubric or criteria** (a link, a pasted block, or a file). They get back a page where every finding is
numbered, written in plain English first, and carries two checkboxes: **AI handle** and **Dismiss**. They
tick, press **Copy handoff**, and paste the result back into chat. The session then executes exactly the
AI-handle items and never touches the dismissed ones.

## Non-negotiables

1. **Capture verbatim, never summarised.** A reader that "cleans" a typo destroys the finding. Every
   capture step says verbatim, character for character, with the original capitalisation.
2. **Record staleness.** Note the `as of` timestamp every API hands back. Some connectors serve page bodies
   that are hours old, and a finding read off a stale copy is worthless.
3. **The primary artifact is whatever gets graded or judged.** Everything else is annex. Get this wrong and
   the whole audit optimises the wrong surface. Ask if it is not obvious.
4. **Never blame the author for someone else's boilerplate.** Templates, distributed headers and generated
   tables are not their defects.
5. **Verify a claim on the live surface, not the capture, whenever structure matters.** A flattened
   export can hide a tab. Open the real page.
6. **Report coverage gaps.** When a lens or a model fails, say so on the board. A round where a
   check crashed must not read as a round where it passed.
7. **A scoped audit names, in its own header, the surface it did not certify.** "Are the facts right"
   and "is it ready" are different questions, and a clean board answers the first while reading as an
   answer to both. Compare the graded document's modified time with the corrections.

## Procedure

### 1. Resolve the inputs

State back, in one line each: the **primary artifact**, the **annexes**, the **standard** (rubric or
criteria), and the **deadline**. Ask only if the primary is truly ambiguous.

Make a working directory: `projects/<name>/.audit/`, or `.tmp/red-pen-<slug>/` if the work has no project. Do
not create a new project folder only to hold an audit.

### 2. Capture every source verbatim

| Source | How |
| --- | --- |
| Google Doc, Slides, Sheets | Your harness's Google Drive connector, with comments if it can. Also the file's metadata (owner, modified time) and permissions. |
| Notion | The Notion connector. Take every page body, every database schema, **every view's config**, all rows with all properties, and the fetch time per page. |
| Drive file (video, deck, PDF) | Metadata and permissions. Existence is not enough: a file that is not shared is a missing artifact. |
| Web page | The `crawl4ai` skill for the full text. A web-fetch tool that answers a question about a page does not give a verbatim capture. |
| Local file | Read it. |

No connector for a source: ask the user to export or paste it, and record the time. Write big captures
straight to disk, so the raw text does not fill the main context. Every capture is read-only.

### 3. Establish verified facts

Write `facts.md`. These checks pay for themselves on every run:

- **Sharing and permissions on every link.** Check as the reader would, signed out or from the live share
  menu. Any probe you use must first pass on a page you know is public, or its answer does not count.
- **What each linked database view displays.** A link to a title-only gallery hides everything behind it.
- **Every date against its weekday.** `python3 -c "import datetime;print(datetime.date.fromisoformat('YYYY-MM-DD').strftime('%A'))"`
- **Counts** (rows, sections, images, links), computed, never recalled.

### 4. Build the pack

`brief.md` (the common rules in `lenses.md`, the author's own style rules, the output contract), the primary
artifact, the rubric, a condensed annex and `facts.md`, joined into `pack.md`. **Keep it under about 80 KB.** A
larger pack can time a model out and gives thinner findings.

### 5. Run the reviewers independently

- **Your own model:** the six lenses in `lenses.md`, one sub-agent each, then a refuter for each
  blocking finding that accuses the work of something false, then the completeness critic. If your harness has
  no sub-agents, do the lenses yourself one after another and write each result to disk before the next.
- **Codex:** `bash tools/cantos/council_model.sh codex <pack> 3300`. It needs the long timeout.
- **DeepSeek:** `bash tools/cantos/council_model.sh deepseek <pack> 2400`. It needs an OpenRouter key.

Six lenses plus two outside models cost real tokens. Run the full set when the user typed `/red-pen` or asked for
several reviewers. Otherwise, or when the deadline is close, do one careful pass yourself and say so on the board.
The outside models are optional. The pack leaves the machine when you send it to them, so ask first if it
holds private material. Before you decide that a model is down, test it with a short prompt: a timeout on a big pack looks
the same as an outage.

### 6. Synthesise

Merge, remove duplicates by quote, and **drop wrong findings rather than padding the list with them.** Say
plainly which model contributed what. Apply every refuter correction, including to findings you wrote yourself.

Then write the findings JSON to the contract at the top of `render_redpen.py`: `meta`, `groups`, `items`,
`panels`. Group items by surface, with the primary artifact first. Add panels for rubric standing, "checked and clean",
and "what I could not verify". The clean list saves the user from checking things again, so it is not optional.

**Never hand-write item numbers into prose.** They are generated from item order and go stale the
moment an item is inserted. Write cross-references only after the final render, then check each one.

### 7. Render and show

```bash
python3 .claude/skills/red-pen/render_redpen.py <findings.json> <out.html>
```

Give the user the page in a way that opens on their device: the file itself on their own computer, or your harness's
private page tool. Reuse the same address when you render again.

### 8. Execute the handoff

**Any item tagged `I could not verify this` is research first, execution second.** Open the primary source and
settle the question before you touch anything. The finding's own assumption is the thing under test. Some of these items
reverse once the source is open. For bibliographic facts, the endpoint is the publisher's deposit
(`api.crossref.org/works/<DOI>`), never an aggregator's copy.

When the user pastes back the handoff, do the **AI HANDLE** items and nothing else. Do not touch the
**DISMISSED** ones: a dismissal is a decision, not an oversight. **Recompute every count that the batch could
have moved, after the batch, from the live surface.** Items are executed one at a time and none of them knows what the
others changed. Then check your own new sentences against `facts.md` before you report.

When research reverses a finding, say so and leave the artifact alone. On a surface the user also edits by hand,
make small old-text to new-text edits on a fresh copy, never a full overwrite. Writing into the user's live document needs
their explicit yes.

## Writing the findings

Each item carries `sev` (block, fix, polish), `axis`, `where`, `quote` (verbatim, so that a search finds it),
`plain`, `why`, `fix`, `effort`, `who` (ai, you, both) and an optional `tag`.

- `plain` is one short sentence in ordinary words. It is the only thing the user reads on the first pass.
- `fix` gives the literal replacement text in the author's register, never a description of one.
- `who` is the triage that makes the AI-handle column usable. Be honest, not optimistic.
- `tag` carries provenance where it matters: `verified by me`, `I could not verify this`.

Severity: **block** costs a rubric band, **fix** reads as sloppy, **polish** is cosmetic. Inflated severity costs trust
in the whole list.

**Never let a finding recommend which measurement to keep, and never rank the options by what scores
better.** When two datasets in one submission disagree, show the conflict and hand the choice back to the author's raw
record. The reviewer cannot know which reading was taken, and to pick the one that gives the nicer result is to
fabricate data. Say this in the brief, because the wrong answer is the persuasive one.

**An item whose `fix` is "no change" is not a finding and must not be tickable.** It belongs in the
checked-and-clean panel, because the handoff turns a numbered item into an instruction to act.

## Files

| File | Purpose |
| --- | --- |
| `.claude/skills/red-pen/lenses.md` | The common rules, six lens prompts, the refuter and the completeness critic |
| `.claude/skills/red-pen/render_redpen.py` | Findings JSON to HTML, with the JSON contract in its docstring |
| `tools/cantos/council_model.sh` | Calls Codex and DeepSeek |
