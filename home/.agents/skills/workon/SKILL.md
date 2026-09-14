---
name: workon
description: Work on a Jira ticket - fetches details, sets up a worktree, plans implementation, and hands off to the dev agent. Use when the user says "work on TICKET-123", "pick up this ticket", or references a Jira issue to implement.
---

Work on Jira ticket: $ARGUMENTS

Follow these steps in order:

### 1. Fetch Jira Ticket Details
- Use the Jira MCP tool to fetch the issue details for the ticket ID provided in $ARGUMENTS
- Extract: summary, description, acceptance criteria, issue type, and any linked issues or subtasks
- Print a concise summary of the ticket for the user

### 2. Worktree & Branch Setup

- Determine the repo root: `git rev-parse --show-toplevel`
- Check the current branch: `git branch --show-current`
- If the current branch already matches the ticket ID (contains the ticket ID string), skip worktree creation and work directly in the current directory. Tell the user you're working in-place on the existing branch.
- Otherwise, create a worktree so the user's current branch is never affected:
  - Fetch latest from origin: `git fetch origin`
  - Check if a branch already exists for this ticket: `git branch -a --list "*$ARGUMENTS*"`
  - Create the worktree in a sibling directory named after the ticket:
    - If a branch exists: `git worktree add ../{TICKET_ID} {BRANCH_NAME}`
    - If no branch exists: `git worktree add -b {TICKET_ID} ../{TICKET_ID} $(git symbolic-ref refs/remotes/origin/HEAD --short)`
  - Tell the user where the worktree was created

### 3. Examine the Codebase
- Based on the ticket description, identify which files and modules are relevant in the worktree
- Read the relevant source files to understand the current state
- Note any related tests that exist

### 4. Create Implementation Plan
- Break the ticket into concrete implementation steps
- Each step should reference specific files and what changes are needed
- Present the plan to the user and **wait for approval** before proceeding

### 5. Implement
- Execute the approved plan step by step in the worktree
- If working in a worktree, all file reads, edits, writes, and shell commands MUST use the worktree path, not the original repo path
- Follow the project conventions in its AGENTS.md or CLAUDE.md
- Make incremental progress - don't try to change everything at once
- Pause after each major step to let the user review and discuss before continuing

### 6. Lint & Test
- Run the project's lint and typecheck commands (from its AGENTS.md, CLAUDE.md, or package scripts) and fix violations without suppressing rules
- Run the existing related tests with the project's test command
- Write new tests for any new behavior introduced
- Run the full unit test suite one final time to confirm no regressions

### 7. Suggest Commit Message
- Draft a commit message based on all changes made
- Subject line: imperative mood, 50 chars or less, summarize the change
- Body: explain WHY the change was made, not what - the diff shows what
- Present the message to the user for review

### 8. Summary
- Print a summary of all changes made (files modified/created, tests added)
- If working in a worktree, remind the user of the worktree location so they can navigate to it
- Do NOT commit or push - wait for the user to explicitly ask
- If working in a worktree, do NOT remove it - the user will manage its lifecycle
