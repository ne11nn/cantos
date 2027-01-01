# Signs of AI Writing

Reference for identifying AI-generated writing patterns. Paraphrased from [Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), maintained by WikiProject AI Cleanup.

Use when: diagnosing why AI detection tools flag a piece of writing.

Use this to explain a detector flag, not as a style guide for drafting. Tone and idea outrank the score. The word list describes older models; judge the pattern, not the word.

---

## Patterns

To rewrite flagged text in the user's own voice, use the `write-like-me` skill. To draft without these habits, load `llm-writing`.

**Content**

- **Significance Inflation:** ties mundane details to grand themes. Stands/serves as, is a testament, vital/crucial/pivotal role, reflects broader, marking/shaping, key turning point, enduring legacy.
- **Vague Authority Attribution:** opinions with no named source. Industry reports, Observers have cited, Experts argue, Some critics, Several sources, as widely acknowledged.
- **Superficial Analysis (-ing phrases):** highlighting, underscoring, emphasizing, reflecting, symbolizing, contributing to, fostering, showcasing, cultivating.
- **Promotional Language:** boasts a, vibrant, rich (figurative), nestled, in the heart of, groundbreaking, renowned, breathtaking, stunning, diverse array.

**Language and grammar**

- **AI Vocabulary Density:** several of these in one passage. Additionally, align with, crucial, delve, enduring, enhance, fostering, garner, highlight (verb), interplay, intricate/intricacies, key (adjective), landscape (abstract), pivotal, showcase, tapestry (abstract), testament, underscore (verb), valuable, vibrant.
- **Copula Avoidance:** in place of is/are/has. Serves as, stands as, marks, represents [a], features, offers, boasts.
- **Negative Parallelisms:** "not only…but also", "it's not just X, it's Y".
- **Elegant Variation (Synonym Cycling):** a new synonym each time instead of the same word.
- **Rule of Three Overuse:** ideas forced into threes.

**Style**

- **Em Dash Overuse**
- **Boldface Overuse:** bold with no regard to importance.
- **Inline-Header Vertical Lists:** bullets that open with a bold header and a colon.
- **Title Case in Headings**

**Structure and tone** (the ones detectors flag most in formal and academic writing)

- **Over-Formal Sentence Architecture:** every sentence has the same multi-clause shape. GPTZero reason tags: Robotic Formality, Sophisticated Clarity.
- **Mechanical Transition Uniformity:** nearly every sentence or paragraph opens on a transition (Similarly, However, Yet, Additionally, In both cases). Some are correct in academic writing, so break the uniformity and keep the rest: at most 2 in a row. GPTZero reason tags: Mechanical Transitions, Formulaic Flow.
- **Technical Jargon Accumulation:** two or more technical terms in one clause. Unpack one of them. GPTZero reason tags: Technical Jargon, Mechanical Precision.
- **Impersonal Passive Constructions:** "is attributable to," "is precisely what makes," "are related to how they are being used," "argues that" as primary verb, "suggests that" repeatedly. GPTZero reason tags: Impersonal Tone.
- **Perfect Uniform Polish:** every sentence at the same register and complexity. Fix only where the sameness also reads badly. Then make one sentence more direct or change its length.

**Communication**

- **Collaborative Communication Artifacts:** I hope this helps, Of course!, Would you like me to, let me know, here is a, Certainly!
- **Knowledge-Cutoff Disclaimers:** as of [date], Up to my last training update, While specific details are limited, based on available information.
- **Filler Phrases:** In order to, Due to the fact that, At this point in time, It is important to note that, has the ability to.

---

## Self-Improvement

Add a pattern here only when it recurs across pieces, proposed at `/wrap`, with a before/after example from the actual flagged text. Leave `llm-writing` alone: it describes habits, not detector output.

---

## GPTZero — what actually moves the score

GPTZero weighs structural and tonal regularities more heavily than individual word choice. Lexical tweaks alone rarely move the score; structural shifts do.

**High-risk patterns to look for first:**

- Over-formal architecture (every paragraph follows the same shape)
- Mechanical transitions ("Furthermore", "Moreover", "Additionally" stacked)
- Jargon accumulation (multiple terms-of-art per sentence)
- Impersonal passives ("It is observed that...", "It must be acknowledged...")
- Uniform polish — every sentence reads at the same register and length

**Highest-leverage fixes:**

- Sentence splitting — split a sentence only where it carries two ideas
- Jargon unpacking — replace term-of-art clusters with plain restatement
- Subject-first cadence — where most sentences open on a transition word, start some with a concrete subject

Apply these before tweaking individual words.

## Flags to leave alone

A flag is not evidence on its own. Detectors score some human sentences as high risk.

- *Formulaic Organization* on a piece whose structure is the point (a manual, a recipe, a parody of a form). Flattening it to dodge the flag breaks the piece.
- *Promotional Tone* or *Mechanical Writing* where the voice is deliberately promotional or deadpan.
- *Helper Language* on an assistant's annotation that was pasted along with the text. Strip every annotation before you scan.

Three tells are worth fixing in casual prose. Model drafts often have no contractions ("it is" for "it's"). They join two independent clauses with "and you" where a person would stop the sentence. They choose an abstract verb phrase where a concrete one was available.
