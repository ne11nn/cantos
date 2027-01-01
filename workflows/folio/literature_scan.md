# Workflow: Literature Scan

**Owner:** folio · **Accessible by:** all

A dated, repeatable scan of what is already published on a research topic, and a check that nobody has published your claim yet. The record lets you show that a claim was new on a date, instead of only saying it.

**Use it when** you choose a research question, before you commit to a claim, and again during a live project.

**Input:** the topic and the exact claim. **Output:** `projects/<name>/lit-scan-<YYYY-MM-DD>.md` with the searches, the papers and the verdict.

It follows the idea of a PRISMA review (written searches, written criteria, a screening log) without a full meta-analysis.

---

## 1. Define the search

Write these in the log before you search:

1. The **claim** in one sentence.
2. The **search strings:** main terms, synonyms, and the known papers whose citations you will follow.
3. The **criteria** for including a paper: dates, type of venue, and what counts as on topic.

## 2. Search several sources

Each one finds what the others miss. Use those that fit the field:

| Source | Good for |
| --- | --- |
| arXiv, or the field's preprint server | The newest work. Sort by date and check the last three months |
| Semantic Scholar or Google Scholar | Who cites whom. Follow the citations of the key papers |
| OpenReview | Papers under review at machine-learning venues |
| Connected Papers | The papers around one known paper |
| PubMed, ERIC, JSTOR and similar | Medicine, education, humanities |

Use web search first. Use `browser-agent` for a site that needs clicks.

## 3. Screen

For each candidate, record the title, authors, venue, date, link, and what they tested and found in one or two lines. Open the paper. Do not summarize from a search result. Write down why you excluded an on-topic paper.

## 4. Verdict

Answer directly in the log:

1. Is the exact claim already published? If yes, say so and name the nearest open question.
2. What is already done well, so that you must not repeat it?
3. What is still open, and why?

If the claim survives, call it new **as of this date**.

## 5. Run it again

- Within about two weeks before the main work starts, and again before submission.
- Write a new dated file each time. Keep the old ones, because they show how the field moved.
- Put the verdict in the project's `context.md` under Active Issues.

---

## Honesty rule

Name the limits of the scan: languages, sources that you could not open, and how many results you read. A scan that skips a source without saying so looks complete and is not.
