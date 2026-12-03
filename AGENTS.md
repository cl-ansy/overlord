# overlord

Global config for AI coding agents, symlinked into `$HOME` by `links.sh`.

## Layout

- `home/` mirrors `$HOME` exactly. A file at `home/.claude/foo` lands at `~/.claude/foo`.
- `home/AGENTS.md` is the global instruction source. `home/.claude/CLAUDE.md` only imports it. Edit `AGENTS.md`, not `CLAUDE.md`.
- `home/.agents/skills` is agent-neutral. Claude Code cannot read it directly, so `links.sh` also links `~/.claude/skills` to it.
- `home/.agents/skills/org/` is the exception: a Claude Code skills-dir plugin for work-only skills (`skills/<name>/SKILL.md`, invoked as `/org:<name>`). `defaultEnabled: false` keeps it off; a machine turns it on with `"org@skills-dir": true` under `enabledPlugins` in the gitignored `local/settings.overlay.json`. A skill goes here only if it's useless outside work. Generic workflows with the company plumbing (review, ship, the orchestrators) stay in core.
- There is no `commands/` directory. Claude Code deprecated it in favor of skills. An explicit-only command is a skill with `disable-model-invocation: true`.
- `home/.claude/` holds Claude-only config: `settings.json`, hooks, statusline, `agents/`.

## Rules

- Never hardcode absolute paths or a username. Use `~` in `settings.json` hooks and agent files.
- Adding a new top-level entry under `home/` requires no `links.sh` change. Adding a path that must be merged into an existing `$HOME` directory means adding it to `MERGE_DIRS`.
- Skills must follow the open `SKILL.md` spec so they work outside Claude.
- No secrets, tokens, or machine-specific state in this repo.
- Run `links.sh` after restructuring and confirm nothing landed in `~/.dotfiles_backup` that you didn't expect.
