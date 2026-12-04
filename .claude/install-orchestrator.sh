#!/usr/bin/env bash
# Install the orchestrator kit (agents + /orchestrate + /eval-change) elsewhere.
#   .claude/install-orchestrator.sh /path/to/other/repo   # project level
#   .claude/install-orchestrator.sh --user                 # ~/.claude, every project
# Existing files are not overwritten (pass --force to overwrite).
set -euo pipefail
SRC="$(cd "$(dirname "$0")/.." && pwd)"
FORCE=0; DEST=""
for a in "$@"; do case "$a" in --force) FORCE=1;; --user) DEST="$HOME";; *) DEST="$a";; esac; done
[ -n "$DEST" ] || { echo "usage: $0 <repo dir> | --user [--force]"; exit 1; }
cp_safe() { mkdir -p "$(dirname "$2")"
  if [ -e "$2" ] && [ $FORCE = 0 ]; then echo "skip (exists): $2"; else cp "$1" "$2"; echo "+ $2"; fi; }
for f in explorer builder judge critic; do cp_safe "$SRC/.claude/agents/$f.md" "$DEST/.claude/agents/$f.md"; done
for f in orchestrate eval-change; do cp_safe "$SRC/.claude/commands/$f.md" "$DEST/.claude/commands/$f.md"; done
if [ "$DEST" != "$HOME" ]; then
  cp_safe "$SRC/runs/README.md" "$DEST/runs/README.md"
  [ -e "$DEST/runs/index.md" ] || head -4 "$SRC/runs/index.md" > "$DEST/runs/index.md"
fi
echo "Done. Start a new Claude Code session there so the agent types load, then: /orchestrate <task>"
