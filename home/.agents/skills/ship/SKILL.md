---
name: ship
description: Prepare the current work to be merged - runs tests, type checks, lints, gets a code review, commits, and creates a PR. Use when the user says "ship it", "let's merge", "prepare a PR", or wants to finalize their work.
disable-model-invocation: true
---

Prepare the current work to be merged. $ARGUMENTS

Run through this checklist in order - stop and report if anything fails:

1. **Understand the change** - find the base branch with `git symbolic-ref refs/remotes/origin/HEAD --short`, read `git diff {BASE}...HEAD`, and summarize what it does in one sentence
2. **Run tests** - execute the test suite; if no tests exist, flag it
3. **Type check** - run the project's type check command if it has one
4. **Lint** - run the project linter if configured
5. **Code review** - spawn the `reviewer` agent to review the diff. Pass it the output of `git diff {BASE}...HEAD` and any relevant Jira ticket context (look for a ticket ID in the branch name). Wait for it to complete.
6. **Present review findings** - show the reviewer's findings to the user. If there are critical issues, stop and let the user decide whether to fix them or proceed.
7. **Stage changes** - add relevant files (never `git add .` blindly)
8. **Write commit message** - imperative mood, explain the WHY, not the what
9. **Create PR** - call `mcp__github__create_pull_request` with `owner`, `repo` (parse both from `git remote get-url origin`), `title` (short), `head` (the current branch), `base` (from step 1), and `body`. Body includes: what changed, why, how to test, and reviewer findings summary. Use the GitHub MCP, not the `gh` CLI, which fails TLS against github.example.com in the sandbox. If a call returns `Missing user context in authorization header`, call `mcp__github__eiam_login` once (environment `prod`) and retry. The branch must already be pushed; if it isn't, tell the user instead of pushing (never push unasked).

Do not skip steps. Do not commit or push without running checks first.
If the project has a CI pipeline, note what checks will run.
