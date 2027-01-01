#!/usr/bin/env bash
# council_model.sh — invoke an external model headlessly for the llm-council skill.
#
# Usage:   council_model.sh <codex|deepseek> <prompt-file> [timeout-seconds]
# Output:  the model's answer text on stdout, exit 0.
# Failure: prints "__COUNCIL_MODEL_UNAVAILABLE__: <reason>" to stderr, exits non-zero,
#          so the caller can reassign that council seat to Claude and keep going.
#
# codex runs in a read-only sandbox; deepseek is called over the OpenRouter HTTP API
# (a stateless completion). Council advisors only reason — they never touch files.
# deepseek auth = OPEN_ROUTER_API_KEY (from the environment, else the repo-root .env).
# Override the DeepSeek model with COUNCIL_DEEPSEEK_MODEL (default deepseek/deepseek-chat).
# Accessible by: all. Owner: cantos.
set -uo pipefail

SENTINEL="__COUNCIL_MODEL_UNAVAILABLE__"
fail() { echo "${SENTINEL}: $1" >&2; exit 1; }

# Portable timeout. macOS ships NEITHER `timeout` NOR `gtimeout` (coreutils is not
# installed by default), so a bare `timeout` call makes every branch below fail with
# "command not found" and the whole council silently degrades to Claude-only.
# Fall back to perl's alarm, which is always present on macOS.
if command -v timeout >/dev/null 2>&1;    then run_to() { timeout "$@"; }
elif command -v gtimeout >/dev/null 2>&1; then run_to() { gtimeout "$@"; }
else run_to() { perl -e 'alarm shift; exec @ARGV' "$@"; }
fi

MODEL="${1:-}"
PROMPT_FILE="${2:-}"
TIMEOUT="${3:-120}"

[ -n "$MODEL" ] || fail "no model specified (expected codex|deepseek)"
[ -n "$PROMPT_FILE" ] || fail "no prompt file specified"
[ -f "$PROMPT_FILE" ] || fail "prompt file not found: $PROMPT_FILE"

case "$MODEL" in
  codex)
    command -v codex >/dev/null 2>&1 || fail "codex CLI not on PATH"
    OUT="$(mktemp)"
    # --output-last-message captures ONLY the final assistant message (no session noise).
    if run_to "$TIMEOUT" codex exec --sandbox read-only \
         -o "$OUT" - < "$PROMPT_FILE" >/dev/null 2>/dev/null; then
      if [ -s "$OUT" ]; then
        cat "$OUT"; rm -f "$OUT"; exit 0
      fi
      rm -f "$OUT"; fail "codex returned empty output"
    fi
    rm -f "$OUT"; fail "codex exec failed or timed out after ${TIMEOUT}s"
    ;;
  deepseek)
    command -v curl >/dev/null 2>&1 || fail "curl not on PATH"
    command -v python3 >/dev/null 2>&1 || fail "python3 not on PATH"
    # Key from env, else pull it from the gitignored .env. Check this checkout's root,
    # then the main checkout (so it also works when run from a linked worktree, whose
    # own tree has no .env). .env is gitignored, so it lives only in working trees.
    if [ -z "${OPEN_ROUTER_API_KEY:-}" ]; then
      ENVDIRS=("$(git rev-parse --show-toplevel 2>/dev/null)" \
               "$(dirname "$(git rev-parse --git-common-dir 2>/dev/null)" 2>/dev/null)")
      for d in "${ENVDIRS[@]}"; do
        if [ -n "$d" ] && [ -f "$d/.env" ]; then
          OPEN_ROUTER_API_KEY="$(grep -E '^OPEN_ROUTER_API_KEY=' "$d/.env" | head -1 | cut -d= -f2- | tr -d '"'\''')"
          [ -n "$OPEN_ROUTER_API_KEY" ] && break
        fi
      done
    fi
    [ -n "${OPEN_ROUTER_API_KEY:-}" ] || fail "OPEN_ROUTER_API_KEY not set and not found in repo .env"
    MODEL_ID="${COUNCIL_DEEPSEEK_MODEL:-deepseek/deepseek-chat}"
    # Build the request body with python so the prompt is safely JSON-escaped.
    BODY="$(PROMPT="$(cat "$PROMPT_FILE")" MODEL_ID="$MODEL_ID" python3 -c \
      'import json,os; print(json.dumps({"model":os.environ["MODEL_ID"],"messages":[{"role":"user","content":os.environ["PROMPT"]}]}))')" \
      || fail "failed to build request body"
    RESP="$(run_to "$TIMEOUT" curl -sS https://openrouter.ai/api/v1/chat/completions \
              -H "Authorization: Bearer $OPEN_ROUTER_API_KEY" \
              -H "Content-Type: application/json" \
              -d "$BODY" 2>/dev/null)" \
      || fail "openrouter request failed/timed out after ${TIMEOUT}s"
    OUT="$(printf '%s' "$RESP" | python3 -c \
      'import sys,json
d=json.load(sys.stdin)
if "choices" in d and d["choices"]:
    sys.stdout.write(d["choices"][0]["message"]["content"])
else:
    sys.exit(1)' 2>/dev/null)" \
      || fail "openrouter returned no completion (model $MODEL_ID): $(printf '%s' "$RESP" | head -c 200)"
    [ -n "$OUT" ] || fail "deepseek returned empty output"
    printf '%s\n' "$OUT"; exit 0
    ;;
  *)
    fail "unknown model '$MODEL' (expected codex|deepseek)"
    ;;
esac
