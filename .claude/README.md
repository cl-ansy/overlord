# ~/.claude

Global Claude Code configuration: agents, skills, slash commands, and coding standards shared across all projects.

## Structure

```
~/.claude/
├── CLAUDE.md           # Global agent instructions
├── README.md           # This file
├── agents/             # Specialized agents
│   ├── dev.md          # Senior developer - implementation & bug fixes
│   ├── qa.md           # QA engineer - testing & verification
│   ├── pm.md           # Project manager - planning & Jira
│   ├── reviewer.md     # Code reviewer - PR review
│   ├── architect.md    # Software architect - design & strategy
│   ├── devops.md       # DevOps engineer - CI/CD & infra
│   └── docs.md         # Technical writer - documentation
├── skills/             # Auto-triggered workflows
│   ├── forge/          # /forge      - idea -> ticket -> implement -> review
│   ├── glean/          # /glean      - search company knowledgebase via Glean
│   ├── obsidian/       # /obsidian   - manage Obsidian vault from terminal
│   ├── review-pr/      # /review-pr  - find PR, review in background
│   ├── scaffold/       # /scaffold   - generate modules from conventions
│   ├── ship/           # /ship       - test, review, commit, PR
│   ├── standup/        # /standup    - daily update from Jira + git
│   ├── ticketize/      # /ticketize  - idea -> Jira ticket (assigned to you)
│   ├── triage/         # /triage     - prioritize backlog, suggest next ticket
│   └── workon/         # /workon     - Jira ticket -> worktree -> implement
└── commands/           # Explicit slash commands
    ├── refactor.md     # /refactor   - targeted refactoring
    ├── spec.md         # /spec       - idea -> implementation plan
    ├── secure.md       # /secure     - security audit
    ├── debug.md        # /debug      - systematic debugging
    ├── explain.md      # /explain    - plain-English code explanation
    ├── perf.md         # /perf       - performance audit
    ├── cleanup.md      # /cleanup    - remove dead code & stale comments
    ├── docs.md         # /docs       - write or update documentation
    └── test.md         # /test       - write unit tests
```

## Agents

Seven specialized agents, each with a clear role and constrained toolset.

| Agent | Model | Tools | Can Spawn | Key Trait |
|-------|-------|-------|-----------|-----------|
| **dev** | opus | Read, Edit, Write, Bash, Glob, Grep | qa | `acceptEdits` - writes code without prompting |
| **qa** | sonnet | Read, Edit, Write, Bash, Glob, Grep | - | Writes tests, never touches source files |
| **pm** | sonnet | Read, Write, Glob, Grep | dev, architect | Plans and specs, manages Jira, no code |
| **reviewer** | opus | Read, Bash, Glob, Grep | - | Read-only code review |
| **architect** | opus | Read, Glob, Grep, Bash | - | Read-only design and system decisions |
| **devops** | sonnet | Read, Edit, Write, Bash, Glob, Grep | - | `acceptEdits` - CI/CD, Docker, infra |
| **docs** | sonnet | Read, Write, Edit, Glob, Grep | - | Technical writing only |

### Delegation chain

```
pm ──> architect   (consult on feasibility)
pm ──> dev         (implement approved plan)
dev ──> qa         (verify after implementation)
review-pr skill ──> reviewer   (background PR review)
```

### Using agents

**Direct delegation** - name the agent and the task:

```
"Use the dev agent to add pagination to the users endpoint"
"Have the architect evaluate Redis vs Memcached for session caching"
"Get the pm to break down the search feature into tickets"
```

**Chained workflows** - describe the pipeline, Claude coordinates:

```
"Have the pm spec out the notification system, then once I approve, use dev to implement it"
"Use the architect to design the caching layer, then have dev build it"
```

**Parallel work** - run multiple agents concurrently:

```
"In parallel: have dev fix the auth bug on feature-auth, and have qa write tests for payments"
```

**Implicit delegation** - just describe what you want, Claude picks the agent:

```
"Review the PR for feature-x"       -> triggers review-pr skill -> spawns reviewer
"Create a ticket for fixing search"  -> triggers ticketize skill -> uses Jira MCP
"Ship it"                            -> triggers ship skill
```

### Tips

- **Be specific about scope.** "Fix the login bug" beats "fix bugs."
- **Use pm first for big features.** Get a plan before throwing dev at something ambiguous.
- **Let the chain work.** Dev spawns qa automatically - you don't need to ask for both.
- **Use worktree isolation for parallel dev work** on different branches to avoid file conflicts.
- **Review agent output before acting on it.** Agents report back, you decide next steps.
- **Agents are tools, not autonomous collaborators.** They do exactly what's asked, report back, and wait. You steer.

## Skills vs Commands

**Skills** (`.claude/skills/`) are auto-triggered based on natural language. They support complex multi-step workflows, background agents, and Jira/GitHub integrations. Use `/skill-name` or just describe what you want.

**Commands** (`.claude/commands/`) are simple prompt templates invoked explicitly with `/command-name`. They inject structured instructions into the conversation. Best for focused, single-purpose tasks.

Rule of thumb: if it needs external integrations, multi-step orchestration, or should trigger from natural language, make it a skill. If it's a structured prompt you invoke deliberately, keep it as a command.

## Install

These files live in the overlord repo at `~/Code/overlord/.claude/`. Symlink them into `~/.claude/` via `links.sh`, or manually:

```bash
# Back up anything existing first
cp ~/.claude/CLAUDE.md ~/.claude/CLAUDE.md.bak 2>/dev/null

# Symlink User settings
ln -sf ~/Code/overlord/.claude/settings.json ~/.claude/settings.json

# Symlink custom status line
ln -sf ~/Code/overlord/.claude/statusline.sh ~/.claude/statusline.sh

# Symlink global instructions
ln -sf ~/Code/overlord/.claude/CLAUDE.md ~/.claude/CLAUDE.md

# Symlink commands, skills, and agents directories
ln -sf ~/Code/overlord/.claude/commands ~/.claude/commands
ln -sf ~/Code/overlord/.claude/skills ~/.claude/skills
ln -sf ~/Code/overlord/.claude/agents ~/.claude/agents
```

After this, all agents, skills, and commands are available in any Claude Code session.

## Per-Project Overrides

Add a `CLAUDE.md` at the root of any project to extend or override the global config:

```markdown
# Project: my-api

Extends global config. Project-specific rules:
- Use Zod for all input validation
- Postgres via Drizzle ORM - never raw SQL
- All endpoints require JWT auth middleware
```

## Customizing

- Edit `CLAUDE.md` to change global coding standards and workflow rules
- Add new `.md` files to `agents/` to create specialized agents
- Add new directories to `skills/` with a `SKILL.md` to create auto-triggered workflows
- Add new `.md` files to `commands/` to create explicit slash commands
- Use `$ARGUMENTS` in a command or skill file to capture what's typed after the name
