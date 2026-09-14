#!/usr/bin/env bash
# Symlink everything under home/ into $HOME at the same relative path.
#
# Directories in MERGE_DIRS are shared with other tools (Claude Code writes
# session state into ~/.claude, ~/.config belongs to many programs), so their
# children are linked individually instead of the directory itself.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HOME_SRC="$REPO_DIR/home"
BACKUP_DIR="$HOME/.dotfiles_backup/$(date +%Y%m%d_%H%M%S)"

MERGE_DIRS=(".claude" ".config")

link() {
  local src="$1"
  local dest="$2"

  if [[ -L "$dest" && "$(readlink "$dest")" == "$src" ]]; then
    printf '  skip   %s\n' "$dest"
    return
  fi

  if [[ -L "$dest" ]]; then
    rm "$dest"
  elif [[ -e "$dest" ]]; then
    mkdir -p "$BACKUP_DIR"
    mv "$dest" "$BACKUP_DIR/"
    printf '  backup %s -> %s\n' "$dest" "$BACKUP_DIR/$(basename "$dest")"
  fi

  mkdir -p "$(dirname "$dest")"
  ln -s "$src" "$dest"
  printf '  link   %s -> %s\n' "$dest" "$src"
}

is_merge_dir() {
  local name="$1"
  for merge in "${MERGE_DIRS[@]}"; do
    [[ "$name" == "$merge" ]] && return 0
  done
  return 1
}

link_tree() {
  local src_dir="$1"
  local dest_dir="$2"
  local entry name

  for entry in "$src_dir"/.[!.]* "$src_dir"/*; do
    [[ -e "$entry" ]] || continue
    name="$(basename "$entry")"
    if [[ -d "$entry" ]] && is_merge_dir "$name"; then
      link_tree "$entry" "$dest_dir/$name"
    else
      link "$entry" "$dest_dir/$name"
    fi
  done
}

echo "Mirroring home/ into $HOME"
link_tree "$HOME_SRC" "$HOME"

# Claude Code only discovers skills under ~/.claude, so point it at the
# agent-neutral copy in ~/.agents.
echo "Linking Claude Code to ~/.agents"
link "$HOME/.agents/skills" "$HOME/.claude/skills"
