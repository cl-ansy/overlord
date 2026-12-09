# overlord

Global config for AI coding agents, symlinked into `$HOME` by `links.sh`.

## Layout

- `home/` mirrors `$HOME` exactly. A file at `home/.claude/foo` lands at `~/.claude/foo`.
- `home/AGENTS.md` is the global instruction source. Claude Code reads `AGENTS.md` natively only at project level, so `home/.claude/CLAUDE.md` imports it for user level. Edit `AGENTS.md`, not `CLAUDE.md`.
- This repo has no root `CLAUDE.md`. Claude Code reads `AGENTS.md` here directly, and adding a `CLAUDE.md` would stop that.
- `home/.agents/skills` is agent-neutral. Claude Code cannot read it directly, so `links.sh` also links `~/.claude/skills` to it.
- `home/.claude/CLAUDE.md` also imports `~/.claude/context/index.md`, a private local include that is not in this repo. Work-specific values (hosts, Slack channels, IDs) go there, never in tracked files. Skills and agents refer to "the work context" instead of naming them.
- There is no `commands/` directory. Claude Code merged commands into skills and treats `commands/` as the older format. An explicit-only command is a skill with `disable-model-invocation: true`.
- `dashboard/` is a local workflow dashboard, a program rather than config, so it sits outside `home/` and is not linked. Machine-specific settings for it go in the gitignored `dashboard/.env`.
- `overlord.py` is the workflow state CLI over `state/overlord.db`. `home/.local/bin/overlord` is a relative symlink to it, and `links.sh` merges `.local` and `bin` so only that file is linked. Schema changes are new entries appended to `MIGRATIONS`, never edits to old ones.
- `home/.claude/` holds Claude-only config: `settings.json`, hooks, statusline, `agents/`, and `orchestrator-rules.md`, which the orchestrator agents read on their first turn.

## Rules

- Never hardcode absolute paths or a username. Use `~` in `settings.json` hooks and agent files.
- Adding a new top-level entry under `home/` requires no `links.sh` change. Adding a path that must be merged into an existing `$HOME` directory means adding it to `MERGE_DIRS`.
- Skills must follow the open `SKILL.md` spec so they work outside Claude.
- No secrets, tokens, or machine-specific state in this repo.
- Keep `README.md` in step when adding or removing a skill, agent or hook.
- Run `links.sh` after restructuring and confirm nothing landed in `~/.dotfiles_backup` that you didn't expect.
