# overlord

Centralized configuration for AI coding agents. One repo to manage instructions, skills, commands, and settings that get symlinked into `$HOME`.

## Structure

```
overlord/
├── AGENTS.md                  # Instructions for agents editing this repo
├── CLAUDE.md                  # @AGENTS.md
├── links.sh                   # Mirrors home/ into $HOME
├── links.local.sh             # Optional per-machine overrides (gitignored)
└── home/                      # Mirrors $HOME 1:1
    ├── AGENTS.md              # Global coding standards (agent-neutral)
    ├── .agents/               # Agent-neutral config
    │   ├── AGENTS-typescript.md   # Language template for project AGENTS.md files
    │   └── skills/            # Workflows and slash commands (open SKILL.md spec)
    │       └── org/        # Work-only skills, a Claude Code plugin (off by default)
    └── .claude/               # Claude Code only
        ├── CLAUDE.md          # @../AGENTS.md
        ├── settings.json      # Permissions, hooks, model, sandbox
        ├── statusline.sh
        ├── notify.sh          # Desktop notification hook
        └── agents/            # Subagents (dev, qa, pm, reviewer, ...)
```

`home/` mirrors `$HOME` exactly, so a file at `home/.claude/foo` lands at `~/.claude/foo`. Directories shared with other tools (`.claude`, `.config`) have their children linked individually so runtime state stays put.

Claude Code only discovers skills under `~/.claude`, so `links.sh` also links `~/.claude/skills` to `~/.agents/skills`. Other agents that read `~/.agents/skills` natively (Codex) need nothing extra.

For machine-specific behavior, add a gitignored `links.local.sh`. It's sourced before linking and can append to `MERGE_FILES` (paths relative to `$HOME` that `links.sh` should leave alone) and define `post_link()` to handle them. Anything it needs can live in the gitignored `local/` dir. Machines without the file get plain symlinks.

## Install

```bash
git clone git@github.com:cl-ansy/overlord.git ~/Code/overlord
bash ~/Code/overlord/links.sh
```

Existing files are moved to `~/.dotfiles_backup/<timestamp>/`. Re-running is safe.

## Customizing

- Edit `home/AGENTS.md` for global coding standards and workflow rules
- Add directories with `SKILL.md` to `home/.agents/skills/` for workflows and slash commands
- Add work-only skills to `home/.agents/skills/org/skills/` (see [Work-only skills](#work-only-skills))
- Add `.md` files to `home/.claude/agents/` for Claude subagents
- Use `$ARGUMENTS` in a command or skill file to capture what's typed after the name

## Agents

Claude Code subagents, each with a clear role and constrained toolset.

| Agent | Model | Tools | Can Spawn | Key Trait |
|-------|-------|-------|-----------|-----------|
| **dev** | opus | Read, Edit, Write, Bash, Glob, Grep | qa | `acceptEdits` - writes code without prompting |
| **qa** | sonnet | Read, Edit, Write, Bash, Glob, Grep | - | Writes tests, never touches source files |
| **pm** | sonnet | Read, Write, Glob, Grep | dev, architect | Plans and specs, manages Jira, no code |
| **reviewer** | opus | Read, Bash, Glob, Grep | - | Read-only code review |
| **architect** | opus | Read, Glob, Grep, Bash | - | Read-only design and system decisions |
| **devops** | sonnet | Read, Edit, Write, Bash, Glob, Grep | - | `acceptEdits` - CI/CD, Docker, infra |
| **docs** | sonnet | Read, Write, Edit, Glob, Grep | - | Technical writing only |
| **postgres-schema-analyst** | - | Read, Glob, Grep, Bash | - | Read-only schema review |
| **team-reviewer** | - | Read, Bash, Glob, Grep, SendMessage | - | Narrow-lane reviewer for `/review-team` |

### Delegation chain

```
pm ──> architect   (consult on feasibility)
pm ──> dev         (implement approved plan)
dev ──> qa         (verify after implementation)
review skill ──> reviewer   (background PR review)
```

### Using agents

**Direct delegation** - name the agent and the task:

```
"Use the dev agent to add pagination to the users endpoint"
"Have the architect evaluate Redis vs Memcached for session caching"
```

**Chained workflows** - describe the pipeline, Claude coordinates:

```
"Have the pm spec out the notification system, then once I approve, use dev to implement it"
```

**Parallel work** - run multiple agents concurrently:

```
"In parallel: have dev fix the auth bug on feature-auth, and have qa write tests for payments"
```

**Implicit delegation** - just describe what you want, Claude picks the agent:

```
"Review the PR for feature-x"       -> triggers review skill -> spawns reviewer
"Create a ticket for fixing search"  -> triggers ticketize skill -> uses Jira MCP
"Ship it"                            -> triggers ship skill
```

### Tips

- **Be specific about scope.** "Fix the login bug" beats "fix bugs."
- **Use pm first for big features.** Get a plan before throwing dev at something ambiguous.
- **Let the chain work.** Dev spawns qa automatically - you don't need to ask for both.
- **Use worktree isolation for parallel dev work** on different branches to avoid file conflicts.
- **Review agent output before acting on it.** Agents report back, you decide next steps.

## Skills

Everything under `home/.agents/skills/` is a skill. Two kinds:

**Auto-triggered workflows** (forge, ship, review, ...) match natural language. Describe what you want or use `/skill-name`.

**Explicit commands** (debug, refactor, test, ...) set `disable-model-invocation: true` so they only run when you type `/name`. They are structured prompts for focused, single-purpose tasks.

**tuios variants** (`tuios-review`, `tuios-review-watch`, `tuios-work`) run the same reviews and ticket work with every worker in a visible [tuios](https://tuios.dev) pane and decisions in its Inbox, instead of background subagents and chat go-aheads. The watch and the ticket manager are agents started inside a pane (`claude --agent tuios-review-orchestrator`, `claude --agent tuios-work-orchestrator`); the skills of the same name print how. They share `tuios-review/references/` for the reviewer prompt and the draft and posting rules. tuios itself is configured from the dotfiles repo (`~/.config/tuios`); the sandbox needs the daemon socket allowed (`sandbox.network.allowUnixSockets`), which is machine-local. See `docs/tuios-orchestration.md`.

Rule of thumb: if it should trigger from natural language, leave model invocation on. If it's a prompt you invoke deliberately, turn it off.

### Work-only skills

Skills that only make sense at work (the Brag pipeline, `promote`, `resume-match`, `kb`) live in `home/.agents/skills/org/`, which is a Claude Code [skills-dir plugin](https://code.claude.com/docs/en/plugins/loading): a folder with `.claude-plugin/plugin.json` and its skills under `skills/<name>/SKILL.md`. Everything else in `home/.agents/skills/` stays plain SKILL.md that any agent can read.

- **Off by default.** `plugin.json` sets `defaultEnabled: false`, so a machine loads none of it unless asked.
- **On per machine.** Add `"enabledPlugins": {"org@skills-dir": true}` to the gitignored `local/settings.overlay.json`; the settings merge in `links.local.sh` puts it into `~/.claude/settings.json`.
- **Namespaced.** Its skills are invoked as `/org:brag`, `/org:brag-log`, and so on.
- **Claude-only on purpose.** Agents that scan `~/.agents/skills` one level deep don't see `org/`, so work skills never load outside Claude Code.

To add a work-only skill, put it in `home/.agents/skills/org/skills/<name>/`. Edits load at the next session start or with `/reload-plugins`.

## Per-Project Overrides

Add an `AGENTS.md` at the root of any project to extend (not replace) the global config. For Claude Code, add a `CLAUDE.md` containing `@AGENTS.md` next to it. Project rules take precedence on conflicts.

A good project-level file includes:
- **Stack specifics** - framework versions, runtime, package manager
- **Commands** - how to run tests, typecheck, lint, dev server, build
- **Architecture** - key directories, what lives where, naming conventions
- **Environment** - required env vars (names only, not values), where `.env.example` is
- **Constraints** - anything that must not change (public API shape, DB schema, etc.)

Language templates live in `home/.agents/` and can be imported: `@~/.agents/AGENTS-typescript.md`.

```markdown
# Project: my-api

@~/.agents/AGENTS-typescript.md

- Runtime: Node 22, pnpm
- Framework: Fastify + Zod
- DB: Postgres via Drizzle ORM - never raw SQL
- Tests: `pnpm test`, `pnpm typecheck`
```
