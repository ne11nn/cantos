---
name: llm-council
description: "Cross-model council of 7 advisors (Claude, GPT, DeepSeek) for one high-stakes decision. Not for an ordinary choice, a yes/no or a lookup. Triggers: 'council this', 'run the council', 'war room this', 'pressure-test this'. '--deep' = council of councils."
---

# LLM Council (Cross-Model)

You ask one model a question, you get one answer shaped by one model's biases. The council fixes that twice over: it runs your decision through 7 advisors who each think from a fundamentally different angle, AND it seats those advisors across three different models (Claude, Codex/GPT, DeepSeek) so the perspectives are genuinely independent rather than the same model wearing different hats. The advisors review each other's work anonymously, then a chairman synthesizes everything into one verdict that tells you where they agree, where they clash, the blind spots they caught, and what to actually do.

This is adapted from Andrej Karpathy's LLM Council. His version dispatches to multiple models and has a chairman synthesize. This version does the same, runs inside your coding harness, and adds two thinking lenses the original roster lacked (time-horizon and stakeholder).

---

## when to run the council

The council is for decisions where being wrong is expensive. It costs real tokens and a few minutes — spend them only when the stakes justify it. For an ordinary choice, answer directly, and offer the council in one line if the stakes are high.

Good council questions:
- "Should I launch a $97 workshop or a $497 course?"
- "Which of these 3 positioning angles is strongest?"
- "Should I take offer X now or wait for Y?"
- "I'm thinking of pivoting the product from X to Y. Am I crazy?"
- "Should this be a skill or a workflow?"

Bad council questions:
- "What's the capital of France?" (one right answer)
- "Write me a tweet" (creation, not judgment)
- "Summarize this doc" (processing, not judgment)

If you already know the answer and just want validation, the council will likely tell you things you don't want to hear. That's the point.

---

## the seven advisors

Each advisor is a thinking style, not a job title. They are chosen to create tension with each other.

### 1. The Contrarian
Hunts for what's wrong, missing, or going to fail. Assumes the idea has a fatal flaw and tries to find it. If everything looks solid, digs deeper. Not a pessimist — the friend who saves you from a bad deal by asking the question you're avoiding.

### 2. The First Principles Thinker
Ignores how things are normally done and asks whether you're even solving the right problem. Strips the decision to its fundamentals and rebuilds from there. Challenges the framing itself, not just the options.

### 3. The Expansionist
Looks for the upside you're underweighting — the bigger version of the idea, the second-order wins, the option you dismissed too fast. Where the Contrarian shrinks the idea to test it, the Expansionist stretches it to see how big it could get.

### 4. The Outsider
Responds with zero assumed context, as if hearing the situation cold. Catches the curse of knowledge — the things you think are obvious that aren't, the jargon that hides a weak idea, the assumptions you stopped questioning. Deliberately naive on purpose.

### 5. The Executor
Only cares what you actually do Monday morning. Turns the decision into concrete first steps and a sequence. Also the capacity check: do you have the time, money, energy, and skill to actually pull this off, or is this a plan for a person who doesn't exist? Allergic to abstraction.

### 6. The Long-Game Thinker
Projects the decision out 1, 3, and 5 years. Cares about reversibility (which doors does this open or close, and can you walk it back?), compounding effects, and second-order consequences nobody priced in. Asks what this looks like long after the excitement fades.

### 7. The Stakeholder
Argues from inside the mind of whoever is most affected — the customer, the reviewer, the teammate, the audience, the future you. Not "what do I think of this" but "what does the person on the other end actually want, fear, and decide?" Where the Outsider has no context, the Stakeholder has a specific point of view to defend.

When the stakeholder is a specific real person nobody has interviewed, this seat produces a MODEL of them, not evidence about them — and its fluency is a property of the model, not of its accuracy. In one run it returned invented first-person testimony from a real adviser: the most persuasive answer in the set and the least evidenced.

**The tensions:** Contrarian vs Expansionist (downside vs upside). First Principles vs Executor (rethink everything vs just move). Long-Game vs Executor (years out vs Monday morning). The Outsider keeps everyone honest with fresh eyes; the Stakeholder keeps everyone honest about who this is really for.

---

## model-to-seat map

Seats are distributed across models so the council is genuinely cross-model, not one model role-playing seven times. The fresh-eyes and adversarial roles deliberately go to models other than the host.

The table assumes that Claude is the host, the model of the harness you are in. In another harness, the Claude seats go to that harness's own model. If the host is already Codex, run its two external seats on any other model you can reach, or say that they ran on the host.

| Seat | Model | Why this model |
| --- | --- | --- |
| Contrarian | **Codex / GPT** | A different model hunting for flaws finds flaws Claude rationalizes away. |
| Long-Game Thinker | **Codex / GPT** | Strong structured multi-step reasoning over horizons. |
| Expansionist | **DeepSeek** (via OpenRouter) | Different architecture and training surfaces upside angles Claude and GPT converge away from. |
| Outsider | **DeepSeek** (via OpenRouter) | A genuinely different model with no shared context is the truest fresh-eyes. |
| First Principles | **Claude** | Has the workspace context to challenge the framing precisely. |
| Executor | **Claude** | Has the workspace/project context to ground Monday-morning steps. |
| Stakeholder | **Claude** | Context-rich role; benefits from the scanned project files. |

**When a seat fails.** The helper returns a sentinel and a non-zero exit. On a 429, retry once after about 20 seconds. On a timeout, retry once with the timeout at 300. Then seat a sub-agent on the host model and record the substitution in the transcript and the verdict ("Outsider: DeepSeek unavailable, ran on the host"). The council never stops because a model is missing. If only the host model is available, run all seven seats on it and say plainly that this run is not cross-model.

**The Codex seats are not context-free.** `council_model.sh` runs `codex exec` in the repo root, so Codex loads `AGENTS.md` and can read repo files. Say so in the transcript when a seat's independence matters.

---

## how to run it (standard mode)

### step A — scan for context
The user's question is the tip of the iceberg. Before framing, quickly read what's relevant:
- The project-root `CLAUDE.md` (system identity, constraints, communication style).
- `projects/<name>/context.md` if the decision concerns a project.
- `decisions/log.md` for prior related decisions.
- Any `.tmp/council/` transcripts in this repo, to avoid re-counciling settled ground.
- Anything the user explicitly referenced or attached, plus obviously relevant data (if it's a pricing call, find revenue/launch history).

Keep it fast. You are gathering the context the advisors need, not writing a report.

### step B — frame the question
Rewrite the user's input into one neutral prompt: the decision, the options, and the relevant context, with no thumb on the scale. The advisors all receive this same framed prompt. If the framing leans, the council just echoes the lean back.

### step C — convene the seven seats (in parallel)

**Host-model seats** (First Principles, Executor, Stakeholder): spawn one sub-agent each, in parallel, each with the advisor brief below + the framed question. If your harness has no sub-agents, write the seats one after another, and finish each before you start the next. Make sure that each answer comes back to you: in some harnesses a background agent's final message is not delivered, so its brief must end with an explicit step to send the complete answer to the main session. The same applies to the peer-review dispatch in step D.

**External seats** (Contrarian, Long-Game on Codex; Expansionist, Outsider on DeepSeek): for each, write the advisor brief + framed question to a temp file and call the helper:

```bash
mkdir -p .tmp/council
PF=$(mktemp .tmp/council/seat.XXXXXX)
cat > "$PF" <<'PROMPT'
<advisor brief for this seat>

QUESTION / DECISION:
<framed question>
PROMPT
tools/cantos/council_model.sh codex "$PF" 150   # or: deepseek
```

If the helper exits non-zero (stdout/stderr contains `__COUNCIL_MODEL_UNAVAILABLE__`), spawn that seat on the host model instead and note the substitution. Use the repo-root-relative path `tools/cantos/council_model.sh`, or its absolute path if the working directory is elsewhere.

**Advisor brief template** (fill `{ROLE NAME}` and `{role description from the roster above}`):

```
You are {ROLE NAME} on an advisory council pressure-testing a decision. Your single job is to think about this decision purely through your lens and nothing else.

YOUR LENS: {role description from the roster above}

Rules:
- Stay fully in your lens. Do not try to be balanced — the other six advisors cover the other angles. Your value is the depth of your one perspective.
- Be specific and concrete. No generic advice that would apply to any decision.
- Be honest even if it is unwelcome. Flattery is useless here.
- Any claim about what a specific real person thinks, has scheduled, or is currently doing is a MODEL, not evidence. Label it as one in the sentence that makes it. Never invent first-person testimony, an internal monologue, a calendar, a pronoun, or biographical detail for a real individual.
- 200-350 words. Lead with your sharpest point.
- End with one line: your lens's bottom-line take on the decision.
```

Keep the modelled-claim rule in the shared template. Any seat that needs a real person to behave predictably will invent how, not only the Stakeholder.

### step D — anonymized peer review
Collect all 7 answers. Strip every role name and model attribution and relabel them A through G in a shuffled order. Then run ONE review pass per participating model (the host always; Codex and DeepSeek if they seated any advisor — so up to 3 reviewers). Each reviewer sees all 7 anonymized answers and the framed question, via this prompt:

```
You are reviewing the anonymized outputs of an advisory council. Seven advisors independently answered the question below. You do not know who wrote what. Judge the arguments, not the authors.

QUESTION:
<framed question>

ANSWERS:
[A] ...
[B] ...
... through [G]

For the SET as a whole, answer:
1. Which one or two arguments are strongest and most decision-relevant, and why?
2. What is the biggest blind spot — something NO answer adequately addressed?
3. Check every recommendation against the HARD CONSTRAINTS stated in the question — word caps, deadlines, budgets, counts, whatever the artifact cannot exceed. Name any advice that is impossible or far more expensive than its author thinks. Cost the group's agreed fix, not just the outlier's.
4. If you had to change the group's collective recommendation in one way, what would it be?

Be concise and specific. 250 words max.
```

Always keep question 3. A council agrees on what to change and nobody prices it, because each seat reasons about the content and none re-reads its limits. In one run a seat said to "stretch further" on texts that already sat a few words under a hard word cap.

(For Codex/DeepSeek reviewers, deliver this via the helper, same as step C.)

### step E — chairman synthesis (host model)

**Check the facts before you synthesize, and publish the corrections.** You delegated the reasoning, but the premises are yours (`references/sub-agent-conventions.md`). Seats invent with confidence, also in the user's own domain, and peer review does not always catch it. Check each factual or measurable claim that carries weight against the repo or the source, and measure what can be measured. Then list the corrections in the verdict, so that the user knows which criticisms survived. In one run, claims from four of the seven seats failed this check, and three of those read as the sharpest lines in their answers.

One pass gets everything: the framed question, the 7 answers now DE-anonymized with their role + model labels restored, and all the peer reviews. It produces the verdict:

```
You are the Chairman of a cross-model advisory council. Synthesize the seven advisors and their peer reviews into a final verdict for the user. Follow the system's communication style: no emojis, minimal em-dashes and colons, no forced rule-of-three, direct and scannable.

Produce, in this order:
- WHERE THE COUNCIL AGREES: the genuine consensus (skip anything only one advisor said).
- WHERE IT CLASHES: the real disagreements and what each side is optimizing for.
- BLIND SPOTS CAUGHT: what the peer review surfaced that no single advisor owned.
- RECOMMENDATION: a clear, decisive call. Pick a side. Note the key condition that would flip it.
- NEXT STEP: one concrete thing to do first.
- CONFIDENCE: high / medium / low, one line of why.

Wherever a Stakeholder claim about a specific real person carries weight in your verdict, label it as modelled rather than known. If nobody has actually asked that person, asking them is the NEXT STEP.

Note any seat that ran on a substitute model (degradation) so the user knows the cross-model coverage of this run.
```

### step F — output
- Save the full transcript to `.tmp/council/<UTC-timestamp>-transcript.md`: the framed question, every advisor answer (with role + model), the peer reviews, and the chairman verdict. This is the audit trail.
- Present the chairman verdict inline in the chat. That is the deliverable. Do not dump the full transcript inline — point to the saved file.
- No auto-generated HTML report (deliberately slimmed; the markdown verdict is the substance).

Total: about 4-6 minutes for a standard run.

---

## deep mode (council of councils)

For `council this --deep <question>` or "deep council this", read `deep.md`.

---

## notes
- The helper runs external models without side effects (codex: read-only sandbox; deepseek: a stateless OpenRouter completion). Advisors only reason; they never touch files.
- Richer input means sharper output. If the user's framing is thin, pull context in step A rather than asking them to repeat themselves.
- For a decision with a quantitative core (pricing, unit economics, performance), COMPUTE the hard numbers first and put them in the framed question — extract them from the real source (code, data), don't hand the council assumptions. The council judges the decision; it does not do the arithmetic, and one wrong input number propagates into all seven seats. (In one pricing council, a code-extraction pass first corrected two cost assumptions, so every seat then judged real margins.)
- **Unanimous convergence on one REPLACEMENT is evidence the replacement is generic, not that it is right.** Advisors disagreeing about whether something is broken is signal; advisors independently handing you the same substitute line, design, or framing is the median answer surfacing, because that is what "most obvious next move" means across seven readers. Diagnosis converging = trust it. Prescription converging = suspect it, and check what the convergent option costs that the original had. Observed once on an essay: five of seven seats replaced the same closing line with near-identical resolutions, and the peer-review pass used that very convergence to argue for keeping the original.
- This skill is owned at the Cantos/shared level and is available to every assistant. It is most valuable for business, life and system-architecture decisions, and least useful for pure execution work.
