---
name: forge
description: End-to-end pipeline from idea to implementation. Creates a Jira ticket, designs the approach, implements in a worktree, tests, and reviews. Use when the user says "forge", "build this idea", "take this from idea to code", or wants the full pipeline from concept to implementation.
disable-model-invocation: true
---

Take the following idea from concept to implementation: $ARGUMENTS

## Phase 1: Plan (inline - user approves before code is written)

### 1.1 PM - Ticket & Spec
Spawn the `pm` agent to:
- Analyze the idea in $ARGUMENTS
- Search Jira for related or duplicate tickets
- Create a Jira ticket with: summary, description, acceptance criteria, and technical notes. Assign it to the current user (use the Jira MCP tool to look up the current user first).
- Write an implementation spec: problem, approach, files to change, ordered steps, edge cases, and open questions
- Return: the Jira ticket ID/URL and the full spec

### 1.2 Architect - Feasibility Review
Spawn the `architect` agent to review the pm's spec:
- Evaluate the proposed approach for feasibility and trade-offs
- Flag any architectural risks, missing considerations, or better alternatives
- Confirm or suggest changes to the file list and implementation steps
- Return: verdict (approve / revise) with reasoning

### 1.3 Approval Gate
Present to the user:
- Jira ticket URL and summary
- The implementation spec (with any architect revisions)
- Architect's assessment
- **Wait for explicit user approval before proceeding to Phase 2**
- If the user requests changes, loop back through pm/architect as needed

## Phase 2: Build (background - user reviews when done)

### 2.1 Worktree Setup
- Fetch latest: `git fetch origin`
- Check if a branch already exists for the ticket: `git branch -a --list "*{TICKET_ID}*"`
- Create the worktree under `~/Code/dump/worktrees/` (`mkdir -p` it first):
  - If branch exists: `git worktree add ~/Code/dump/worktrees/{TICKET_ID} {BRANCH_NAME}`
  - If no branch: `git worktree add -b {TICKET_ID} ~/Code/dump/worktrees/{TICKET_ID} $(git symbolic-ref refs/remotes/origin/HEAD --short)`
- Tell the user the worktree location

### 2.2 Dev - Implement
Spawn the `dev` agent (subagents run in the background) and pass it:
- The worktree path (all work must happen there)
- The Jira ticket summary and acceptance criteria
- The approved implementation spec
- Instructions to:
  1. Implement the spec step by step in the worktree
  2. Run the project's lint and typecheck commands (from its AGENTS.md, CLAUDE.md, or package scripts) and fix violations without suppressing rules
  3. The dev agent will automatically spawn qa to write and run tests
  4. Commit the work on the worktree branch (imperative subject, body explains WHY not what). Don't push
  5. Report back with: files changed, tests written, lint/test results, and the commits made

### 2.3 Reviewer - Code Review
When the dev agent completes, spawn the `reviewer` agent to:
- Review all changes in the worktree against the Jira ticket's acceptance criteria
- Check for correctness, types, error handling, security, complexity, naming, and test coverage
- Verify completeness against the spec - flag anything missing or out of scope
- Return findings in standard review format

### 2.4 Approval Gate
Present to the user:
- Summary of all changes (files modified/created, tests added)
- Dev agent's commits (`git log --oneline` on the worktree branch)
- QA results (tests run, pass/fail, coverage gaps)
- Reviewer's findings (requirements gaps, critical issues, suggestions)
- Jira ticket URL
- Worktree location
- **Wait for user to decide next steps** (push, revise, or discard)
- Do NOT push or remove the worktree
