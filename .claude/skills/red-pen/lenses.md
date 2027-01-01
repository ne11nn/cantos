# Red pen: reviewer prompts

Each reviewer gets the common rules, the absolute paths of the evidence files, and one lens. Reviewers do not see each other's findings.

## Common rules (every reviewer)

- Read every evidence file in full before you do anything.
- The primary artifact is `<primary>`. Everything wrong in it costs marks directly. Treat the author's extra criteria as binding.
- Every finding carries the exact offending text in `quote`, so that a search can find it. If you cannot quote it, do not report it.
- Label anything unconfirmed as unverified. Do not assert it.
- `plain` is one short sentence that a tired reader understands at once: what is wrong, with no jargon and no rubric codes ("The date says 1026 instead of 2026."). `why` is the full explanation.
- `fix` is the literal replacement text. `effort` is an honest estimate: 2 min, 10 min, 30 min, 1 hr+.
- `who` is `ai` if an assistant with write access could do it alone, `you` if it needs the author (their judgement, memory, photo, recording, opinion), `both` if an assistant can draft it and the author must supply or approve content.
- `axis` is UNCLEAR, UNFORMATTED or SUSPICIOUS.
- Never report a defect in material the author did not write as the author's defect.
- Do not fix anything. Report only.

## The six lenses

**Structure.** Check completeness against the brief's own instructions. List every section, item or artifact the brief or rubric asks for by name, and report which exist and which are missing. Then check the table of contents against the actual headings, list numbering, heading nesting, section order, tables for empty cells and missing headers, images for captions, and whether each section holds what its heading promises.

**Prose.** Check the writing itself, exhaustively and mechanically. Quote every duplicated sentence, typo or wrong word, missing word, sentence that trails off, pronoun with no antecedent, aside that contradicts its passage, inconsistent date format, mixed straight and curly quotes, double space, stray capital, unexplained jargon, and passage that reads as machine-made. Each fix is in the author's own register.

**Evidence.** Check every factual, numeric and bibliographic claim against the other evidence files and against the real world. For a bibliographic fact, the endpoint is the publisher's deposit at `api.crossref.org/works/<DOI>`. An aggregator is a lead for finding the DOI and nothing more. Reconcile every number that appears more than once, with denominators. Check every named source against the annex in both directions. Check any claim about what the author did, read or collected against what the evidence shows. Return what you confirmed as correct in a separate list, not as findings.

**Rubric.** Check coverage of the primary artifact as it stands. If the rubric's bands are cumulative, apply that: a miss low down caps everything above it. For each criterion and band, say whether the artifact satisfies it now. Credit an item only if it exists. Never credit a plan, and never credit an annex that the primary artifact does not show. Report each unmet requirement as `block`, with the rubric line as the quote, and name the missing piece that would close it.

**Reader.** Read the primary artifact cold, start to finish, as the assessor will: with thirty of these to mark and no knowledge of the author's other systems. Report every place you had to read twice, every place that looks unfinished, every claim you wanted to challenge, every place that assumes context you do not have, and the impression at the start and at the end. Then name, in one `block` finding, the single biggest thing this artifact fails to show its reader.

**Links.** Check every hyperlink, embed and cross-reference: its text, its destination, and whether the two match. For a linked database or document view, find out what that view displays. Evidence a reader cannot see does not exist to them. Check sharing on every linked file you can reach. Flag any link to a stale or superseded copy.

## The refuter

Use it on findings that are both SUSPICIOUS and `block`, at least the two riskiest per lens.

> Another reviewer claims this defect exists. Your job is to refute it, not to agree. First, find the quoted text verbatim. If it is not there, the finding is refuted. Second, check whether the problem is real, or whether the reviewer misread the context, missed something that resolves it elsewhere, applied a rule that does not apply, or blamed the author for material they did not write. Third, where the claim is bibliographic, numeric or about a live surface, open the primary source. When you are truly uncertain, answer "refuted". A confidently wrong finding costs more than a miss.

## The completeness critic

Runs last, with a list of every surviving finding.

> These lenses have already run, and this is what they found. Name what they missed. Read the evidence yourself and look for a whole section, table, link or artifact that nobody examined, a class of problem no lens was pointed at, something wrong precisely because it looks finished, and a place where a lens confirmed something that is not fine. Return only new findings.
