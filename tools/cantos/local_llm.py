#!/usr/bin/env python3
"""Delegate menial mechanical subtasks to a local Ollama model.

Works wherever Ollama runs. Streams live progress — and, by default, the model's reasoning — to
stderr so the session can watch the model work.
See .claude/skills/local-llm/SKILL.md for when to use this.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

OLLAMA = "http://localhost:11434/api/chat"

# Exact tags from `ollama list`. A tag one char off fails at call time. Set the two
# environment variables to use the models you have, or pass any installed tag to --model.
MODELS = {
    "glm": os.environ.get("LOCAL_LLM_FAST", "glm-4.7-flash:latest"),  # default: fastest on short tasks
    "qwen": os.environ.get("LOCAL_LLM_LARGE", "qwen3.6:35b-mlx"),     # prose, long documents (-mlx tags are Mac only)
}

# Repo root is two parents up from this file (tools/cantos/local_llm.py).
USAGE_LOG = Path(__file__).resolve().parents[2] / ".tmp" / "local-llm-usage.log"


# Runtime knobs, set once by main(). Kept module-level so run_json/run_batch
# inherit them without threading three more parameters through every signature.
CFG = {"num_ctx": 16384, "keep_alive": "30s", "temperature": 0.2}


class LocalLLMError(RuntimeError):
    """Raised when the local model returns nothing usable."""


def chat(prompt, system=None, model="glm", show_thinking=True,
         max_tokens=1024, quiet=False, num_ctx=None, keep_alive=None,
         temperature="inherit"):
    """Call the local model, streaming progress to stderr. Returns (content, thinking, secs).

    Thinking is ON by default: these are reasoning models and the
    reasoning shows whether the answer can be trusted. When thinking is on we raise the budget 16x to leave room
    for a real answer after the chain-of-thought (glm's reasoning measured past
    4,096 tokens on a one-sentence question; num_predict is a ceiling not a
    target, so unused headroom is free). glm's reasoning length is
    non-deterministic — the same prompt can answer in 15s or spend the whole
    budget thinking and return content="". When that happens with thinking on we
    retry the identical request ONCE before raising, since a rerun usually
    lands. Thinking-off empties raise immediately (no reasoning to overrun).
    """
    tag = MODELS.get(model, model)
    budget = max_tokens * 16 if show_thinking else max_tokens

    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    # num_ctx drives RESIDENT memory, not just truncation risk: qwen3.6:35b at
    # num_ctx=16384 sits at 37GB of unified memory against 21GB on disk, which
    # can starve a laptop. Size it to the job — document work
    # keeps 16384, a chunked writing call needs a fraction — and let the model
    # unload promptly afterwards instead of squatting for Ollama's default 5min.
    num_ctx = CFG["num_ctx"] if num_ctx is None else num_ctx
    keep_alive = CFG["keep_alive"] if keep_alive is None else keep_alive
    if temperature == "inherit":
        temperature = CFG["temperature"]
    options = {"num_predict": budget, "num_ctx": num_ctx}
    if temperature is not None:
        options["temperature"] = temperature
    body = json.dumps({
        "model": tag,
        "think": bool(show_thinking),
        "stream": True,
        "keep_alive": keep_alive,
        "options": options,
        "messages": messages,
    }).encode()

    def attempt():
        req = urllib.request.Request(
            OLLAMA, data=body, headers={"Content-Type": "application/json"})
        t0 = time.time()
        content, thinking, n = [], [], 0
        reasoning_open = False
        try:
            stream = urllib.request.urlopen(req, timeout=600)
        except urllib.error.URLError as e:
            raise LocalLLMError(
                f"cannot reach Ollama at {OLLAMA} ({e}). "
                "Is `ollama serve` running? See https://ollama.com to install it."
            ) from e

        for raw in stream:
            if not raw.strip():
                continue
            d = json.loads(raw)
            msg = d.get("message", {})
            if msg.get("thinking"):
                thinking.append(msg["thinking"])
                if not quiet:
                    if not reasoning_open:
                        print("   --- reasoning ---", file=sys.stderr, flush=True)
                        reasoning_open = True
                    print(msg["thinking"], end="", file=sys.stderr, flush=True)
            if msg.get("content"):
                if reasoning_open and not quiet:
                    print("\n   --- answer ---", file=sys.stderr, flush=True)
                    reasoning_open = False
                content.append(msg["content"])
                n += 1
                if not quiet and n % 25 == 0:
                    print(f"   ...{n} tokens, {time.time() - t0:.1f}s",
                          file=sys.stderr, flush=True)
            if d.get("done"):
                break
        return "".join(content).strip(), "".join(thinking).strip(), time.time() - t0

    out, thinking, secs = attempt()
    if not out and show_thinking:
        print("   (thinking ran long and exhausted the budget — retrying once)",
              file=sys.stderr, flush=True)
        out, thinking, secs = attempt()

    if not out:
        raise LocalLLMError(
            f"{tag} returned EMPTY content after {secs:.1f}s — this is a FAILED "
            f"call, not an empty answer. The model spent its {budget}-token budget "
            "thinking. Retry with a larger --max-tokens, or use --no-thinking."
        )
    return out, thinking, secs


def _log_usage(command, model_tag, thinking_on, secs, status, extra=""):
    """Append one usage line per CLI invocation. Must never crash the tool."""
    try:
        USAGE_LOG.parent.mkdir(parents=True, exist_ok=True)
        ts = time.strftime("%Y-%m-%dT%H:%M:%S")
        line = " | ".join([
            ts, command, model_tag,
            f"thinking={'on' if thinking_on else 'off'}",
            f"{secs:.1f}s", status,
        ])
        if extra:
            line += f" | {extra}"
        with open(USAGE_LOG, "a") as f:
            f.write(line + "\n")
    except Exception:
        pass


def _emit(content, secs, model, quiet):
    # Reasoning already streamed live to stderr during chat(); just the footer here.
    if not quiet:
        print(f"[{MODELS.get(model, model)} | {secs:.1f}s]", file=sys.stderr)
    print(content)


def selftest():
    """Runnable checks: happy path (with the thinking default + auto-retry),
    starved budget still raises, and the usage log gains lines."""
    out, _, secs = chat("Reply with exactly the word: ok", quiet=True, max_tokens=32)
    assert out.strip(), f"expected non-empty answer, got {out!r}"
    print(f"PASS  glm round-trip ({secs:.1f}s)")

    out, _, _ = chat("Name the key with no sharps or flats. One word.",
                     model="qwen", quiet=True, max_tokens=32)
    assert out.strip(), f"expected non-empty answer, got {out!r}"
    print("PASS  qwen round-trip")

    try:
        chat("Write a 500-word essay on counterpoint.",
             show_thinking=True, max_tokens=1, quiet=True)
    except LocalLLMError as e:
        assert "EMPTY" in str(e)
        print("PASS  empty-content raises LocalLLMError")
    else:
        raise AssertionError("expected LocalLLMError on a starved budget")

    before = sum(1 for _ in open(USAGE_LOG)) if USAGE_LOG.exists() else 0
    _log_usage("selftest", MODELS["glm"], True, 0.1, "OK")
    after = sum(1 for _ in open(USAGE_LOG))
    assert USAGE_LOG.exists() and after > before, "usage log did not gain a line"
    print("PASS  usage log gains lines")

    print("\nAll selftests passed.")


COUNT_KEYS = ("count", "total", "sum", "number_of", "num_", "n_items", "length")


def _warn_on_counts(obj):
    """These models enumerate reliably but COUNT unreliably. Observed:
    asked to count open issues it said 25 (true: 24); asked to list them it got
    all 24 right. Never trust a number it produced — warn loudly."""
    hits = []

    def walk(o, path=""):
        if isinstance(o, dict):
            for k, v in o.items():
                if isinstance(v, (int, float)) and any(
                        c in k.lower() for c in COUNT_KEYS):
                    hits.append(f"{path}{k}={v}")
                walk(v, f"{path}{k}.")
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f"{path}[{i}].")

    walk(obj)
    if hits:
        print(f"\n!! COUNT WARNING: the model produced numeric field(s) "
              f"{', '.join(hits)}. Local models CANNOT count reliably. "
              f"Verify independently (grep/len) before using.\n",
              file=sys.stderr)


def run_json(text, system, model, max_tokens, quiet, show_thinking=True):
    """Get valid JSON out of the model, retrying once with a sharper nudge."""
    sys_prompt = (system or "You are a data extraction assistant.") + \
        " Respond with valid JSON only. No prose, no markdown fences."
    for attempt in (1, 2):
        content, _, secs = chat(text, system=sys_prompt, model=model,
                                show_thinking=show_thinking,
                                max_tokens=max_tokens, quiet=quiet)
        clean = content.replace("```json", "").replace("```", "").strip()
        try:
            parsed = json.loads(clean)
        except json.JSONDecodeError as e:
            if attempt == 2:
                raise LocalLLMError(f"model did not return valid JSON: {e}\n{clean[:300]}")
            if not quiet:
                print(f"   (invalid JSON, retrying: {e})", file=sys.stderr)
            sys_prompt += " Your last reply was not parseable. Output ONLY a JSON value."
            continue
        _warn_on_counts(parsed)
        if not quiet:
            print(f"[{MODELS.get(model, model)} | {secs:.1f}s | valid JSON]",
                  file=sys.stderr)
        return parsed


def run_batch(items, system, model, max_tokens, quiet, show_thinking=True):
    """One call per item, with per-item progress. A failed item becomes null."""
    results = []
    for i, item in enumerate(items, 1):
        if not quiet:
            print(f"[{i}/{len(items)}] {str(item)[:60]}...", file=sys.stderr, flush=True)
        try:
            # str() coercion: a non-string item would otherwise surface as a
            # misleading HTTP 400 from Ollama instead of just being sent as text.
            content, _, secs = chat(str(item), system=system, model=model,
                                    show_thinking=show_thinking,
                                    max_tokens=max_tokens, quiet=True)
            results.append(content)
            if not quiet:
                print(f"        -> {content[:70]} ({secs:.1f}s)", file=sys.stderr)
        except LocalLLMError as e:
            print(f"        !! FAILED: {e}", file=sys.stderr)
            results.append(None)
    ok = sum(r is not None for r in results)
    if not quiet:
        print(f"\nbatch done: {ok}/{len(items)} succeeded", file=sys.stderr)
    return results


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=["run", "summarize", "json", "batch", "selftest"])
    p.add_argument("--prompt", help="prompt text (run)")
    p.add_argument("--file", help="read input from this file")
    p.add_argument("--system", help="system prompt")
    p.add_argument("--model", default="glm", metavar="MODEL",
                   help="glm (default, fastest) or qwen (long-doc prose)")
    p.add_argument("--max-tokens", type=int, default=None,
                   help="output budget (default 1024; json mode defaults higher)")
    p.add_argument("--show-thinking", action="store_true",
                   help="stream the model's reasoning to stderr (default)")
    p.add_argument("--no-thinking", action="store_true",
                   help="disable reasoning — faster on short/bulk tasks")
    p.add_argument("--quiet", action="store_true", help="suppress progress")
    p.add_argument("--num-ctx", type=int, default=None,
                   help="context window. Drives RESIDENT memory: qwen 35b at 16384 holds "
                        "37GB of unified memory. Defaults to 16384 for document work "
                        "(json/batch/summarize) and 4096 for run.")
    p.add_argument("--keep-alive", default="30s",
                   help="how long Ollama keeps the model resident after the call "
                        "(default 30s; Ollama's own default is 5m, which squats on RAM)")
    p.add_argument("--temperature", default=None,
                   help="sampling temperature, or 'model' to send none and use the model's "
                        "own default. Defaults to 0.2 for json/batch/summarize (determinism) "
                        "and 'model' for run, so creative writing is not pinned low.")
    a = p.parse_args()

    if a.command == "selftest":
        selftest()
        return

    doc_work = a.command in ("json", "batch", "summarize")
    CFG["num_ctx"] = a.num_ctx if a.num_ctx is not None else (16384 if doc_work else 4096)
    CFG["keep_alive"] = a.keep_alive
    if a.temperature is None:
        CFG["temperature"] = 0.2 if doc_work else None
    else:
        CFG["temperature"] = None if a.temperature == "model" else float(a.temperature)

    if a.max_tokens is None:
        # json lists run long: the verified 24-issue triage cost 1,463 tokens.
        a.max_tokens = 4096 if a.command == "json" else 1024

    text = open(a.file).read() if a.file else (a.prompt or "")
    if not text.strip():
        p.error("need --prompt or --file")

    if a.command == "batch":
        try:
            items = json.loads(text)
        except json.JSONDecodeError as e:
            p.error(f"--file must be a JSON array of strings for batch mode: {e}")
        if not isinstance(items, list):
            p.error("batch --file must contain a JSON array")
        if not a.system:
            p.error("batch mode needs --system describing what to do with each item")

    # --no-thinking wins if both flags are passed; default is thinking on.
    thinking_on = not a.no_thinking
    model_tag = MODELS.get(a.model, a.model)
    t_start = time.time()
    status, extra, exit_code = "OK", "", 0
    try:
        if a.command == "json":
            parsed = run_json(text, a.system, a.model, a.max_tokens, a.quiet, thinking_on)
            print(json.dumps(parsed, indent=2))
        elif a.command == "batch":
            results = run_batch(items, a.system, a.model, a.max_tokens, a.quiet, thinking_on)
            extra = f"items={len(items)} ok={sum(r is not None for r in results)}"
            print(json.dumps(results, indent=2))
        else:  # run / summarize
            if a.command == "summarize":
                system = a.system or (
                    "You are a precise summarization assistant. Summarize the text "
                    "faithfully. Do not invent facts not present in the text.")
                prompt = text
            else:
                system, prompt = a.system, text
            content, _, secs = chat(
                prompt, system=system, model=a.model, show_thinking=thinking_on,
                max_tokens=a.max_tokens, quiet=a.quiet)
            _emit(content, secs, a.model, a.quiet)
    except LocalLLMError as e:
        status = f"FAIL: {str(e)[:80]}"
        print(f"LOCAL LLM FAILED: {e}", file=sys.stderr)
        exit_code = 1
    finally:
        _log_usage(a.command, model_tag, thinking_on, time.time() - t_start, status, extra)

    if exit_code:
        sys.exit(exit_code)


if __name__ == "__main__":
    main()
