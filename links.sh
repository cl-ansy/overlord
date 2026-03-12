# Back up anything existing first
cp ~/.claude/CLAUDE.md ~/.claude/CLAUDE.md.bak 2>/dev/null

ln -sf ~/Code/overlord/.claude/settings.json ~/.claude/settings.json
ln -sf ~/Code/overlord/.claude/statusline.sh ~/.claude/statusline.sh
ln -sf ~/Code/overlord/.claude/CLAUDE.md ~/.claude/CLAUDE.md
ln -sf ~/Code/overlord/.claude/commands ~/.claude/commands
ln -sf ~/Code/overlord/.claude/skills ~/.claude/skills
ln -sf ~/Code/overlord/.claude/agents ~/.claude/agents

