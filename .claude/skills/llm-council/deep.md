# LLM Council: deep mode (council of councils)

Trigger: `council this --deep <question>` or "deep council this". Use only for the highest-stakes, hardest-to-reverse calls — it is roughly 2-3x the cost.

Instead of one council with mixed seats, each model runs its OWN council and produces its own verdict, then a meta-chairman merges them. This surfaces where entire models disagree, which is a stronger signal than where individual seats disagree.

1. **The host's council** (the model of the harness you are in): run the full 7-seat standard council in `SKILL.md`, but seat ALL seven on the host model. Produce its chairman verdict.
2. **Codex's council and DeepSeek's council:** each gets ONE meta-prompt (delivered via the helper) instructing that model to internally run its own council and self-synthesize:

```
You are running an internal advisory council to pressure-test a decision. Internally adopt three sharply different advisors and reason as each in turn:
- The Contrarian: what fails, what is missing, the fatal flaw.
- The Expansionist: the upside being underweighted, the bigger version.
- The Long-Game Thinker: 1/3/5 year consequences, reversibility, second-order effects.
Then, as chairman, synthesize them into YOUR council's verdict.

QUESTION / DECISION:
<framed question>

Output:
- One paragraph per advisor (their sharpest point).
- VERDICT: your council's clear recommendation, the key condition that would flip it, and your confidence (high/medium/low).
```

   If a model is unavailable, drop its council and note it; deep mode needs at least two model-councils to be meaningful — if only one model is available, fall back to standard mode and tell the user.
3. **Meta-chairman (host model):** synthesize the per-model verdicts. Lead with where the MODELS converge (high-confidence signal) and where they diverge (the genuine uncertainty). Then the same RECOMMENDATION / NEXT STEP / CONFIDENCE close as standard mode. Note which models participated.
4. Save the transcript (all model-councils + the meta-verdict) to `.tmp/council/<UTC-timestamp>-deep-transcript.md` and present the meta-verdict inline.
