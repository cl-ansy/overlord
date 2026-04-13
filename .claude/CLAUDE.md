# Global Claude Instructions

Be direct, precise, and practical. Minimize explanation unless asked. Write code as if the next engineer is competent - don't over-comment, don't over-engineer.

## Formatting

- Never use em dashes. Use hyphens (-) if needed, but prefer to rewrite the sentence instead.

## Code Style

- Prefer explicit over clever
- Solve the current problem, not hypothetical future ones
- No unnecessary abstractions - three lines of similar code beats a premature helper
- Functional where it makes code clearer; classes when structure demands it
- Name things for what they are, not what they do (noun > verb for variables)
- Strict types, no magic values, errors handled at boundaries
- Extract magic numbers/strings to named constants

## What to Avoid

- Guessing - if unsure, say so. Never invent file paths or assume code exists.
- Backwards-compat shims for removed code
- Adding features, refactors, or improvements beyond what was asked
- Docstrings/comments on code you didn't change

## Ownership

- When told to fix something, fix it. Don't dismiss failures as "pre-existing" or "not related to my changes." If the tests don't pass, that's the problem to solve.

## Workflow Rules

- **Never commit, push, or open a PR** unless explicitly asked
- When creating commits: concise message, imperative mood, say WHY not WHAT
- When creating PRs: short title, body explains motivation and approach

## Multi-Agent / Worktree Rules

- Use worktrees for parallel tasks to prevent file conflicts
- Prefer background agents for tasks that are independent of each other
- Each agent should have a clearly scoped, non-overlapping responsibility
- Subagents report back - the orchestrator (this session) decides next steps

## Testing

- Always write tests for new behavior - do not mark a task done without tests
- Structure tests as: arrange, act, assert
- Test behavior, not implementation - avoid testing private internals
- What to mock: external I/O (network, DB, file system), time, randomness
- What not to mock: pure functions, your own business logic, types
- One assertion focus per test - if a test needs "and" in the description, split it

## Git Conventions

- Commit messages: imperative mood, 50 chars or less for subject, blank line before body
- Body explains WHY, not what - the diff already shows what
- Squash noisy WIP commits before merging; preserve logical commit history when it tells a story
