#!/usr/bin/env bash
# cloud_setup.sh: run Cantos on an always-on Linux server (Ubuntu or Debian).
#
#   tools/cantos/cloud_setup.sh install   install what is missing (git, tmux, curl, cron, Claude Code)
#   tools/cantos/cloud_setup.sh start     start Cantos in a tmux session that survives a dropped connection
#   tools/cantos/cloud_setup.sh remote    start it in Remote Control mode, to use from a phone or browser
#   tools/cantos/cloud_setup.sh status    show what is installed and what is running
#
# Safe to run again: it skips what is already there. Guide: references/cloud-setup.md
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SESSION="${CANTOS_SESSION:-cantos}"
export PATH="$HOME/.local/bin:$PATH"

have() { command -v "$1" >/dev/null 2>&1; }
die()  { echo "error: $*" >&2; exit 1; }

install_all() {
  [ "$(uname -s)" = Linux ] || die "this script is for a Linux server; on your own computer follow the README Quickstart"
  [ "$(id -u)" -ne 0 ] || die "run this as a normal user with sudo, not as root"
  local missing=()
  have git || missing+=(git)
  have tmux || missing+=(tmux)
  have curl || missing+=(curl ca-certificates)
  have crontab || missing+=(cron)
  if [ "${#missing[@]}" -gt 0 ]; then
    have apt-get || die "install these with your package manager, then run again: ${missing[*]}"
    sudo apt-get update
    sudo apt-get install -y "${missing[@]}"
  fi
  have claude || curl -fsSL https://claude.ai/install.sh | bash
  have claude || die "Claude Code did not install; see https://code.claude.com/docs/en/setup"
  echo "Ready. Next: tools/cantos/cloud_setup.sh start"
}

start_session() { # $1 = name, rest = command
  local name="$1"; shift
  if ! have tmux || ! have claude; then die "run 'tools/cantos/cloud_setup.sh install' first"; fi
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
  for c in git tmux curl crontab claude; do
    if have "$c"; then echo "ok       $c"; else echo "missing  $c"; fi
  done
  tmux list-sessions 2>/dev/null || echo "no tmux sessions running"
}

case "${1:-}" in
  install) install_all ;;
  start)   start_session "$SESSION" claude ;;
  remote)  start_session "$SESSION-remote" claude remote-control ;;
  status)  status ;;
  *)       sed -n '2,9p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
