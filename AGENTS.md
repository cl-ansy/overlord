# overlord

Global config for AI coding agents, symlinked into `$HOME` by `links.sh`.

## Layout

- `home/` mirrors `$HOME` exactly. A file at `home/.claude/foo` lands at `~/.claude/foo`.
- `home/.agents/AGENTS.md` is the global instruction source; `home/.claude/CLAUDE.md` only imports it. Edit `AGENTS.md`, not `CLAUDE.md`.
- Never put an `AGENTS.md` at the top of `home/`. It lands at `~/AGENTS.md`, where Claude Code reads it as a parent of every repo, on top of the import.
- No root `CLAUDE.md`: it would stop Claude Code reading this `AGENTS.md`.
- `home/.agents/skills` is agent-neutral; `links.sh` links `~/.claude/skills` to it.
- `home/.claude/CLAUDE.md` also imports `~/.claude/context/index.md`, a private local include that is not in this repo. Work-specific values (hosts, Slack channels, IDs) go there, never in tracked files. Skills and agents refer to "the work context" instead of naming them.
- No `commands/` directory. An explicit-only command is a skill with `disable-model-invocation: true`.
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
