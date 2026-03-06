# overlord

Centralized configuration for AI coding agents. One repo to manage instructions, settings, and commands that get symlinked into each agent's expected location.

## Structure

```
overlord/
├── .claude/            # Claude Code agent config
│   ├── CLAUDE.md       # Global coding standards and workflow rules
│   ├── settings.json   # User-level settings (model, permissions, hooks)
│   ├── statusline.sh   # Custom status line script
│   └── commands/       # Custom slash commands (review, ship, debug, etc.)
└── links.sh            # Symlinks agent configs into their expected paths
```

## Install

```bash
git clone git@github.com:cl-ansy/overlord.git ~/Code/overlord
bash ~/Code/overlord/links.sh
```

This symlinks each agent's config directory into the location the agent reads from (e.g. `~/.claude/`).

## Adding a new agent

Create a directory for the agent's config files, then add the appropriate symlink commands to `links.sh`.

## Customizing

Agent-specific instructions live in their respective directories. Per-project overrides are handled by each agent's own layering mechanism (e.g. a project-level `CLAUDE.md` extends the global one).
