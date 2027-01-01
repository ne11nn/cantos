#!/usr/bin/env bash
# cloud_setup.sh: run Cantos on an always-on Linux server (Ubuntu or Debian).
#
#   tools/cantos/cloud_setup.sh install [harness]   install what is missing (git, tmux, curl, cron, python3, the harness)
#   tools/cantos/cloud_setup.sh start   [harness]   start Cantos in a tmux session that survives a dropped connection
#   tools/cantos/cloud_setup.sh remote              start Claude Code in Remote Control mode, for a phone or browser
#   tools/cantos/cloud_setup.sh status              show what is installed and what is running
#
# harness: claude (default), codex or antigravity. Set CANTOS_HARNESS to change the default.
# Safe to run again: it skips what is already there. Guide: references/cloud-setup.md
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SESSION="${CANTOS_SESSION:-cantos}"
export PATH="$HOME/.local/bin:$PATH"

have() { command -v "$1" >/dev/null 2>&1; }
die()  { echo "error: $*" >&2; exit 1; }

# The command, the official installer and the setup page of each harness.
pick_harness() {
  case "${1:-${CANTOS_HARNESS:-claude}}" in
    claude)          BIN=claude; URL=https://claude.ai/install.sh;               DOCS=https://code.claude.com/docs/en/setup ;;
    codex)           BIN=codex;  URL=https://chatgpt.com/codex/install.sh;       DOCS=https://developers.openai.com/codex ;;
    antigravity|agy) BIN=agy;    URL=https://antigravity.google/cli/install.sh;  DOCS=https://antigravity.google/docs ;;
    *) die "unknown harness '$1' (use claude, codex or antigravity)" ;;
  esac
}

install_all() {
  [ "$(uname -s)" = Linux ] || die "this script is for a Linux server; on your own computer follow the README Quickstart"
  [ "$(id -u)" -ne 0 ] || die "run this as a normal user with sudo, not as root"
  local missing=()
  have git || missing+=(git)
  have tmux || missing+=(tmux)
  have curl || missing+=(curl ca-certificates)
  have crontab || missing+=(cron)
  have python3 || missing+=(python3)
  if [ "${#missing[@]}" -gt 0 ]; then
    have apt-get || die "install these with your package manager, then run again: ${missing[*]}"
    sudo apt-get update
    sudo apt-get install -y "${missing[@]}"
  fi
  have "$BIN" || curl -fsSL "$URL" | bash
  have "$BIN" || die "'$BIN' is not on your PATH after the install; open a new shell, or see $DOCS"
  echo "Ready. Next: tools/cantos/cloud_setup.sh start${1:+ $1}"
}

start_session() { # $1 = name, rest = command
  local name="$1"; shift
  if ! have tmux || ! have "$1"; then die "'$1' or tmux is missing; run 'tools/cantos/cloud_setup.sh install' first"; fi
  if tmux has-session -t "=$name" 2>/dev/null; then
    echo "'$name' is already running."
  else
    tmux new-session -d -s "$name" -c "$ROOT" "$@"
    echo "Started '$name'."
  fi
  echo "Open it:  tmux attach -t $name     Leave it running:  Ctrl-b, then d"
}

status() {
  local c
  for c in git tmux curl crontab python3 claude codex agy; do
    if have "$c"; then echo "ok       $c"; else echo "missing  $c"; fi
  done
  echo "(one of claude, codex or agy is enough)"
  tmux list-sessions 2>/dev/null || echo "no tmux sessions running"
}

case "${1:-}" in
  install) pick_harness "${2:-}"; install_all "${2:-}" ;;
  start)   pick_harness "${2:-}"; start_session "$SESSION" "$BIN" ;;
  remote)  start_session "$SESSION-remote" claude remote-control ;;
  status)  status ;;
  *)       sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
