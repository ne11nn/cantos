# Workflow: Local LLM Delegation (optional)

**Owner:** Cantos | **Trigger:** mechanical work at volume that could go to a local Ollama model, or a problem with that setup.

The working path is the script `tools/cantos/local_llm.py`, through the `local-llm` skill (`.claude/skills/local-llm/SKILL.md`), which holds the commands and limits. It needs Ollama and enough memory for the model. If this machine has neither, do the work with your normal model.

## When it pays

- The same simple operation over ten or more items: classify, extract, reformat.
- One long document to summarize or to pull fields from.

Keep judgment, final writing and anything that the user will read without checks with the main model.

## Setup

1. Install Ollama from its own site, then pull a model that fits your memory: `ollama pull <tag>`.
2. Copy the exact tag from `ollama list`. A wrong tag fails only when you call it.
3. Set `LOCAL_LLM_FAST` and `LOCAL_LLM_LARGE` to your tags if they differ from the defaults in the script.
4. Run `python3 tools/cantos/local_llm.py selftest`.
5. Record the machine and the models in `context/work.md`.

## Facts that hold

- **Thinking can use up the answer.** Reasoning models think first, within the same token budget. An empty answer with no error is a failed call, and a larger budget may not fix it. Use `--no-thinking` for batch work.
- **Describe the categories when you classify.** Write "scheduling and calendar admin", not an internal name such as `lyren`.
- **A small model lists well and counts badly.** Ask for the items and count them in code.
- **Memory.** Do not load two large models together. Check with `ollama ps`.
- **The first call is slow,** because Ollama loads the model. Later calls are fast.
- **Check a sample.** Read at least a few results yourself before you use the whole batch.
