# overlord

Centralized configuration for AI coding agents. One repo to manage instructions, settings, and commands that get symlinked into each agent's expected location.

## Structure

```
overlord/
├── .claude/            # Claude Code agent config
│   ├── CLAUDE.md       # Global coding standards and workflow rules
│   ├── settings.json   # User-level settings (model, permissions, hooks)
│   ├── statusline.sh   # Custom status line script
│   ├── agents/         # Specialized agents (dev, qa, pm, reviewer, etc.)
│   ├── skills/         # Auto-triggered workflows (forge, glean, obsidian, etc.)
│   └── commands/       # Explicit slash commands (debug, refactor, test, etc.)
└── links.sh            # Symlinks agent configs into their expected paths
```

## Install

```bash
git clone git@github.com:cl-ansy/overlord.git ~/Code/overlord
bash ~/Code/overlord/links.sh
```

This symlinks each agent's config directory into the location the agent reads from (e.g. `~/.claude/`).

## Customizing

- Edit `.claude/CLAUDE.md` for global coding standards and workflow rules
- Add `.md` files to `.claude/agents/` for new specialized agents
- Add directories with `SKILL.md` to `.claude/skills/` for auto-triggered workflows
- Add `.md` files to `.claude/commands/` for explicit slash commands
- Per-project overrides are handled via a project-level `CLAUDE.md` that extends the global one

See [.claude/README.md](.claude/README.md) for full details on agents, skills, commands, and delegation chains.
