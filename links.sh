#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
CLAUDE_DIR="$HOME/.claude"

# Ensure ~/.claude exists
mkdir -p "$CLAUDE_DIR"

TARGETS=(
  "settings.json"
  "statusline.sh"
  "CLAUDE.md"
  "commands"
  "skills"
  "agents"
)

for target in "${TARGETS[@]}"; do
  src="$SCRIPT_DIR/.claude/$target"
  dest="$CLAUDE_DIR/$target"

  if [ ! -e "$src" ]; then
    printf "skip: %s (source not found)\n" "$target"
    continue
  fi

  # Back up existing files/dirs that aren't already symlinks
  if [ -e "$dest" ] && [ ! -L "$dest" ]; then
    printf "backup: %s -> %s.bak\n" "$dest" "$dest"
    mv "$dest" "$dest.bak"
  fi

  ln -sf "$src" "$dest"
  printf "linked: %s -> %s\n" "$dest" "$src"
done
