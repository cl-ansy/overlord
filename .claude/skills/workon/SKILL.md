---
name: workon
description: Work on a Jira ticket - fetches details, sets up a worktree, plans implementation, and executes. Use when the user says "work on TICKET-123", "pick up this ticket", or references a Jira issue to implement.
---

Work on Jira ticket: $ARGUMENTS

Follow these steps in order:

### 1. Fetch Jira Ticket Details
- Use the Jira MCP tool to fetch the issue details for the ticket ID provided in $ARGUMENTS
- Extract: summary, description, acceptance criteria, issue type, and any linked issues or subtasks
- Print a concise summary of the ticket for the user

### 2. Worktree & Branch Setup

IMPORTANT: All work MUST happen in a git worktree so the user's current branch and working directory are never affected.

- Determine the repo root: `git rev-parse --show-toplevel`
- Fetch latest from origin: `git fetch origin`
- Check if a branch already exists for this ticket: `git branch -a --list "*$ARGUMENTS*"`
- Create the worktree in a sibling directory named after the ticket:
  - If a branch exists: `git worktree add ../{TICKET_ID} {BRANCH_NAME}`
  - If no branch exists: `git worktree add -b {TICKET_ID} ../{TICKET_ID} origin/master`
- `cd` into the worktree directory (`../{TICKET_ID}`) and run ALL subsequent commands there
- Tell the user where the worktree was created
- All file reads, edits, writes, and shell commands for the rest of this workflow MUST use the worktree path, not the original repo path

### 3. Examine the Codebase
- Based on the ticket description, identify which files and modules are relevant
- Read the relevant source files to understand the current state
- Note any related tests that exist

### 4. Create Implementation Plan
- Break the ticket into concrete implementation steps
- Present the plan to the user and wait for approval before proceeding
- Each step should reference specific files and what changes are needed

### 5. Implement
- Execute the approved plan step by step
- Write clean, well-structured code following the project conventions in CLAUDE.md
- Make incremental progress - don't try to change everything at once

### 6. Lint
- Run `yarn lint` from the `app/` directory
- Fix all lint violations - do not use eslint-disable comments

### 7. Test
- Run existing related tests to make sure nothing is broken: `yarn test:unit` from the `app/` directory
- Write new tests for any new behavior introduced
- Run the new tests to confirm they pass
- Run the full unit test suite one final time to confirm no regressions

### 8. Suggest Commit Message
- Draft a commit message based on all changes made
- Subject line: imperative mood, 50 chars or less, summarize the change
- Body: explain WHY the change was made, not what - the diff shows what
- Present the message to the user for review

### 9. Summary
- Print a summary of all changes made (files modified/created, tests added)
- Remind the user of the worktree location so they can navigate to it
- Do NOT commit or push - wait for the user to explicitly ask
- Do NOT remove the worktree - the user will manage its lifecycle
