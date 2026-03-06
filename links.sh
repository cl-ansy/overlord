# Back up anything existing first
cp ~/.claude/CLAUDE.md ~/.claude/CLAUDE.md.bak 2>/dev/null

# Symlink User settings
ln -sf ~/Code/overlord/.claude/settings.json ~/.claude/settings.json

# Symlink custom status line
ln -sf ~/Code/overlord/.claude/statusline.sh ~/.claude/statusline.sh

# Symlink global instructions
ln -sf ~/Code/overlord/.claude/CLAUDE.md ~/.claude/CLAUDE.md

# Symlink commands directory
ln -sf ~/Code/overlord/.claude/commands ~/.claude/commands

