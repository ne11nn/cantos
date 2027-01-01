---
name: local-llm
description: "Batch grunt work on local Ollama models: one mechanical operation over 10+ items, or a document over 20 KB to summarize or extract. Needs Ollama on this machine. Under 10 items use a small cloud model. Triggers: 'local llm', 'local model', 'delegate locally'."
---

# local-llm

Hand off busy mechanical subtasks to a local Ollama model so frontier context is spent on judgment, not chores. The interface is one CLI, run from the repo root. Setup notes: `workflows/cantos/local_llm_delegation.md`.

**Before you start:** the skill needs [Ollama](https://ollama.com) on this machine, and the models that the CLI names in its `MODELS` table. Run `ollama list` first. If Ollama is missing, or the machine is too small for the models (about 20 GB each), do the work with a small cloud model instead. The figures below were measured on one Apple Silicon Mac with 48 GB of memory, so expect other numbers on other hardware.

## The CLI — four commands

```bash
# Summarize a document faithfully (built-in no-hallucination system prompt)
python3 tools/cantos/local_llm.py summarize --file projects/<name>/context.md

# One-off transform / rewrite / draft
python3 tools/cantos/local_llm.py run --prompt "Rewrite in one plain sentence: 'Utilize the aforementioned methodology.'"

# Extract fields to JSON (auto-retries once on invalid JSON)
python3 tools/cantos/local_llm.py json --file projects/<name>/context.md --system "Extract: project_name, one_line_purpose, open_thread_count."

# Run the SAME instruction over every item in a JSON array, one call each
python3 tools/cantos/local_llm.py batch --file .claude/skills/local-llm/example-items.json --system "Classify each as one word: positive, negative, or neutral."
```

Progress streams to stderr; the answer goes to stdout. Add `--quiet` to suppress progress. `selftest` runs a built-in round-trip check.

## Thinking is shown by default

The model's reasoning streams live to stderr on every call while the answer goes to stdout. glm's reasoning length is non-deterministic — the identical one-sentence prompt answers in ~12s on one run and burns the whole budget to an EMPTY result on another. That empty case **auto-retries once** before failing, and the rerun usually lands. If it keeps overrunning, use `--no-thinking`.

Add `--no-thinking` for speed-sensitive bulk runs: short tasks drop from ~5-15s back to sub-second. `--show-thinking` is still accepted but redundant (it is the default now). The flag applies to every command, including `json` and `batch`.

## Memory and sampling flags

`--num-ctx` sizes the context window and therefore RESIDENT memory: qwen3.6:35b at 16384 holds **37 GB**
of memory (21 GB on disk), which can starve the machine. Default is now 16384 for document work
(`json`/`batch`/`summarize`, which can be handed a 21KB file) and 4096 for `run`. Raise it when a long
document is the input; a short prompt never needs it.

`--keep-alive` (default `30s`) is how long Ollama keeps the model resident after the call. Ollama's own
default is 5 minutes, which squats on RAM between calls.

`--temperature` accepts a float, or `model` to send none and use the model's own default. Defaults to
0.2 for document work (determinism on extraction) and `model` for `run`, so creative writing is not
pinned to a low-diversity setting — measured, unpinning dropped vocabulary overlap between two runs of
one prompt from 0.486 to 0.305.

## Usage telemetry

Every call appends one line to `.tmp/local-llm-usage.log` (timestamp, command, model, thinking on/off, seconds, OK/FAIL). Check adoption with `tail .tmp/local-llm-usage.log` or count it with `wc -l .tmp/local-llm-usage.log`.

## Model choice

`glm` is the default and an order of magnitude faster on short tasks — use it for everything unless the job is a long-document prose summary, where `--model qwen` reads better.

## Hard rules

- **NEVER accept a count, total, or any arithmetic from a local model.** It enumerates reliably and counts unreliably — verified: it said 25 open issues when there were 24, but listed all 24 correctly. Ask for the list and take `len()` yourself. The `json` command prints a COUNT WARNING on count-like fields — heed it.
- **Never trust a NULL, absence, or "none found" from a local model** — same family as the count rule. Asked to return a field or `unstated` across 40 workflow docs, glm disagreed with verified truth on 13 of them: both false `unstated` where the file states one, AND invented values where the truth was none. Its extraction of text that IS present is reliable; its judgment that something is ABSENT is not. Grep the field's markers yourself to build ground truth, then diff — that pass is part of the job, not review of it.
- Classification needs DESCRIBED categories ("scheduling and calendar admin"), never bare internal names (`folio`, `lyren`) — bare names scored 0–1/5, described 6/6.
- Empty output = a FAILED call. Thinking-on empties auto-retry once first; a persistent empty exits 1 and says so — do not paper over it (raise `--max-tokens`, or use `--no-thinking`).
- Never pair a small explicit `--max-tokens` (under ~256) with thinking on — the reasoning cap is 16x max-tokens and small values starve it into null/empty results (verified: 32 → 2 of 3 batch items failed). For terse answers, omit `--max-tokens` or use `--no-thinking`.
- Delegate mechanical work you can verify at a glance. Never delegate judgment, domain reasoning, or prose the user will read.
- **Volume is the trigger, not menial-ness.** ≥10 same-shape items, or a >20KB document — below that a small cloud model wins on smarts and round-trips. At volume, run `--no-thinking`: reasoning costs ~5-15s PER item and buys nothing on a chore.
- Ollama is unreachable from inside `codex exec`'s default sandbox, which needs `-c sandbox_workspace_write.network_access=true`. Another sandboxed harness may block it too.

## What it's good at (measured)

| Task | Result |
| --- | --- |
| Summarize a 21KB project context | 11s, accurate, no hallucinations |
| Triage 24 issues to JSON | 17s, 24/24 items, 24/24 dates correct |
| Classify with described categories | 6/6, ~0.2s each |
| Count the issues | **WRONG (said 25, actual 24)** |
