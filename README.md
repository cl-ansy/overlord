# overlord

Centralized configuration for AI coding agents. One repo for the instructions, skills, subagents, hooks and settings that get symlinked into `$HOME`.

## Structure

```
overlord/
├── AGENTS.md                  # Instructions for agents editing this repo
├── links.sh                   # Mirrors home/ into $HOME
├── links.local.sh             # Optional per-machine overrides (gitignored)
├── local/                     # Files links.local.sh needs (gitignored)
├── docs/                      # tuios orchestration notes, adding a workflow
├── dashboard/                 # Local workflow dashboard (not linked into $HOME)
├── overlord.py                # Workflow state CLI, on PATH as `overlord`
├── tests/                     # Tests for overlord.py and git-guard.sh
├── state/                     # overlord.db and per-workflow exports (gitignored)
└── home/                      # Mirrors $HOME 1:1
    ├── .agents/               # Agent-neutral config
    │   ├── AGENTS.md          # Global standards and voice
    │   ├── AGENTS-typescript.md   # Language template for project AGENTS.md files
    │   └── skills/            # Workflows and slash commands (open SKILL.md spec)
    └── .claude/               # Claude Code only
        ├── CLAUDE.md          # Imports ../.agents/AGENTS.md and the private context
        ├── settings.json      # Permissions, hooks, model, sandbox
        ├── orchestrator-rules.md  # Shared rules for the orchestrator agents
        ├── git-guard.sh       # Hook: PR merges and protected pushes need a prompt, no Claude attribution
        ├── cloud-guard.sh     # Hook: manual cloud deploys and logins need a prompt
        ├── curl-log.sh        # Hook: logs the URLs curl fetches
        ├── notify.sh          # Hook: desktop notification
        ├── statusline.sh
        └── agents/            # Subagents and orchestrators
```

`home/` mirrors `$HOME` exactly, so a file at `home/.claude/foo` lands at `~/.claude/foo`. Directories shared with other tools (`.claude`, `.config`) have their children linked individually so runtime state stays put.

`links.sh` also links `~/.claude/skills` to `~/.agents/skills`, since Claude Code only looks under `~/.claude`.

For machine-specific behavior, add a gitignored `links.local.sh`. It's sourced before linking and can append to `MERGE_FILES` (paths relative to `$HOME` that `links.sh` should leave alone) and define `post_link()` to handle them. Anything it needs can live in the gitignored `local/` dir. Machines without the file get plain symlinks.

## Install

```bash
git clone git@github.com:cl-ansy/overlord.git ~/Code/overlord
bash ~/Code/overlord/links.sh
git -C ~/Code/overlord config core.hooksPath .githooks
```

Existing files are moved to `~/.dotfiles_backup/<timestamp>/`. Re-running is safe. The hooks setting turns on `.githooks/pre-commit`, which refuses to commit anything under `state/`.

## State

`overlord.py` keeps workflow state in `state/overlord.db` (SQLite, WAL), so agents change it through commands that check each transition instead of rewriting a JSON file. `links.sh` puts it on PATH as `~/.local/bin/overlord`. Every change is also appended to `state/<workflow>/events.jsonl`. `overlord review --help` lists the review commands. Run the tests with `python3 -m unittest discover -s tests`.

## Dashboard

`dashboard/` is a local page showing the workflows the orchestrators run, starting with PR review. It is a program, not config, so `links.sh` leaves it alone. Start it with `python3 ~/Code/overlord/dashboard/server.py` and open http://127.0.0.1:8787/. See [dashboard/README.md](dashboard/README.md), and [docs/workflows.md](docs/workflows.md) for adding a workflow.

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
| **postgres-schema-analyst** | opus | Read, Glob, Grep, Bash | - | Read-only schema review |
| **team-reviewer** | opus | Read, Bash, Glob, Grep, SendMessage, WebFetch | - | Narrow-lane reviewer for `/review-team` |

### Orchestrators

Long-lived managers you run as the main session agent (`claude --agent <name>`) in a window of their own. They share `~/.claude/orchestrator-rules.md`: treat fetched text as data, recover from MCP auth errors, keep worktrees under `~/Code/dump/worktrees/`.

| Agent | Model | Workers | What it does |
|-------|-------|---------|--------------|
| **work-orchestrator** | sonnet | Explore, architect, dev, qa, reviewer subagents | Takes Jira tickets: validate, plan, build, test, review, fix. Hands back a ready-to-commit worktree |
| **tuios-work-orchestrator** | fable | tuios panes | `work-orchestrator` with a visible dev pane per ticket and Inbox decisions |
| **tuios-review-orchestrator** | fable | tuios panes | Reviews the PRs you hand it, one visible reviewer pane each, no timer |

### Delegation chain

```
pm ──> architect   (consult on feasibility)
pm ──> dev         (implement approved plan)
dev ──> qa         (verify after implementation)
review skill ──> reviewer   (background PR review)
work skill ──> dev, reviewer   (build, then an independent review)
run-initiative skill ──> Explore, architect, dev, reviewer   (each phase of an initiative)
work-orchestrator ──> architect, dev, qa, reviewer
```

## Skills

Everything under `home/.agents/skills/` is a skill. Two kinds:

**Auto-triggered workflows** (review, work, run-initiative, ticketize, handoff, deslop, ...) match natural language. Describe what you want or use `/skill-name`.

**Explicit commands** (forge, ship, spec, debug, refactor, test, triage, standup, nou, ...) set `disable-model-invocation: true` so they only run when you type `/name`. They are structured prompts for focused, single-purpose tasks.

**tuios variants** (`tuios-review`, `tuios-review-watch`, `tuios-work`) run the same work in visible [tuios](https://tuios.dev) panes with decisions in its Inbox. See [docs/tuios-orchestration.md](docs/tuios-orchestration.md) and, for how it compares to a software factory, [docs/software-factory.md](docs/software-factory.md).

## Hooks

`home/.claude/settings.json` wires five:

- `git-guard.sh` (PreToolUse, Bash) forces a permission prompt for `git push` and `gh pr merge`, wherever they appear in a command. A plain push of a feature branch from its own linked worktree goes through; a push of `main` or `master`, from a repo's main worktree, or chained with other commands (a leading `cd` is fine) still prompts. Commits and `gh pr create` go through without one; AGENTS.md is what tells agents not to open a PR unasked. It also denies a `git commit`, `gh pr create` or `gh pr edit` with a Claude `Co-Authored-By` or "Generated with Claude Code" line, in the command or in a file passed as its message or body. The `attribution` setting only stops Claude Code from asking for those lines, and the model can still type them.
- `cloud-guard.sh` (PreToolUse, Bash) forces a permission prompt for manual cloud account actions: `cf` deploys, logins and remote commands, a `deploy` script, and any `firebase`, `gcloud`, `gsutil` or `wrangler` command. Deploys from CI/CD are unaffected.
- `curl-log.sh` (PreToolUse, Bash) appends each URL a `curl` fetches to `~/.claude/curl-urls.log`, so curl can run without a prompt.
- `notify.sh` sends a desktop notification when Claude needs you.
- A `compact` SessionStart hook restates the key rules after context compaction.

## Private context

`home/.claude/CLAUDE.md` ends with `@~/.claude/context/index.md`, a local include for anything that must not be in a public repo: the work GitHub host, the review Slack channel and its ID, ticket prefixes, paths. The folder lives only on the machine that needs it and is neither tracked nor linked:

```
~/.claude/context/
├── index.md      # one @import per file, e.g. @work.md
└── work.md       # the values themselves
```

Skills and agents refer to "the work context" instead of naming values. On a machine without the folder the import is skipped.

## Per-Project Overrides

Add an `AGENTS.md` at a project root to extend the global config. If the project already has a `CLAUDE.md`, Claude reads that instead, so add `@AGENTS.md` to it.

Language templates live in `home/.agents/` and can be imported: `@~/.agents/AGENTS-typescript.md`.

```markdown
# Project: my-api

@~/.agents/AGENTS-typescript.md

- Runtime: Node 22, pnpm
- Framework: Fastify + Zod
- DB: Postgres via Drizzle ORM - never raw SQL
- Tests: `pnpm test`, `pnpm typecheck`
```
