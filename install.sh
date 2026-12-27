#!/usr/bin/env bash
# Install the showcase-reel skill for Claude Code and other agents that read ~/.agents/skills.
#   ./install.sh            symlink (edits in this repo apply immediately)
#   ./install.sh --copy     copy instead (for machines where the repo won't stay)
#   ./install.sh --uninstall
set -euo pipefail
NAME=showcase-reel
MODE="${1:-link}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"
SRC="$HERE/skills/$NAME"
[ -f "$SRC/SKILL.md" ] || { echo "skills/$NAME/SKILL.md not found next to this script"; exit 1; }

TARGETS=("$HOME/.agents/skills" "$HOME/.claude/skills")
if [ -n "${CLAUDE_CONFIG_DIR:-}" ] && [ "$CLAUDE_CONFIG_DIR" != "$HOME/.claude" ]; then
  TARGETS+=("$CLAUDE_CONFIG_DIR/skills")
fi

for dir in "${TARGETS[@]}"; do
  dest="$dir/$NAME"
  if [ "$MODE" = "--uninstall" ]; then
    if [ -L "$dest" ] || [ -f "$dest/.installed-by-showcase-reel" ]; then rm -rf "$dest" && echo "removed $dest"; fi
    continue
  fi
  mkdir -p "$dir"
  if [ -e "$dest" ] && [ ! -L "$dest" ] && [ ! -f "$dest/.installed-by-showcase-reel" ]; then
    echo "skip $dest (exists and is not a symlink)"; continue
  fi
  rm -rf "$dest"
  if [ "$MODE" = "--copy" ]; then
    cp -R "$SRC" "$dest" && touch "$dest/.installed-by-showcase-reel" && echo "copied to $dest"
  else
    ln -s "$SRC" "$dest" && echo "linked $dest -> $SRC"
  fi
done
