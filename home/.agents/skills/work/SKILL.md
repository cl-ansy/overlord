---
name: work
description: Work on a Jira ticket - fetches details, checks the ticket still holds, sets up a worktree, then plans and implements with approval gates, in this session. For several tickets at once with background build, test and review agents, run `claude --agent work-orchestrator` in a dedicated window instead. Use when the user says "work on TICKET-123", "pick up this ticket", or references a Jira issue to implement.
---

Work on Jira ticket: $ARGUMENTS

A bare ticket key runs the steps below, in this session. The commands `delegate`, `manage`, `status`, `approve`, `revise`, `feedback`, `drop` and `stop` belong to the orchestrator, which is no longer started from this skill. For any of them, and for `list` (or `help`, or no arguments), don't start, schedule or contact anything. Print this and stop:

```
/work TICKET                       work the ticket here, in this session

claude --agent work-orchestrator   several tickets at once, with background build, test and review agents.
                                   Run it in a dedicated window and type a ticket key (and repo) to start.
                                   Commands, typed bare in that window: approve, revise, feedback, drop, status, stop, list.
                                   State is in ~/Code/overlord/state/work/state.json; starting again resumes from it.
```

If a `work-orchestrator` agent from the old setup is still live in this session (`ListAgents`), say so and suggest `stop`.

## Steps

Follow these steps in order:

### 1. Fetch Jira Ticket Details
- Use the Jira MCP tool to fetch the issue details for the ticket ID provided in $ARGUMENTS
- Extract: summary, description, acceptance criteria, issue type, and any linked issues or subtasks
- Print a concise summary of the ticket for the user

### 2. Check the Ticket Still Holds

Tickets go stale. Someone else may have fixed it, the code may have moved on, or
the premise may have been wrong when it was written. Check before building
anything, and before creating a branch for it.

- Run `git fetch origin` first. The current checkout may be on a stale branch,
  so make the already-fixed check against the default branch tip, not HEAD.
- Find the code the ticket describes and read it. Confirm the described behavior
  is what the code actually does now.
- Check whether it was already fixed:
  `git log --oneline -15 $(git symbolic-ref refs/remotes/origin/HEAD --short) -- <relevant paths>`,
  and look for tests covering the behavior.
- If the ticket cites line numbers, function names, or files, verify they exist.
  Stale references usually mean the ticket predates a refactor.
- Reproduce the problem if it's cheap to do (a unit test, a scratch script). A
  ticket you can't reproduce is a question, not a task.

Then say which of these it is, in one or two sentences:

- **Valid** - reproduced or clearly confirmed in the code. Continue to step 3.
- **Already fixed** - say what fixed it, and stop.
- **Partly valid** - some claims hold, some don't. List which, then continue on
  the parts that hold.
- **Can't tell** - say what you checked and what you'd need. Ask before building.

If the ticket is wrong or stale, say so plainly and stop. Do not silently
reinterpret it into a task that does make sense, and do not pad the scope with
adjacent work you noticed while reading. Both hide the fact that the ticket
needs a decision from a human. Fixing the ticket text is the user's call.

### 3. Worktree & Branch Setup

- Determine the repo root: `git rev-parse --show-toplevel`
- Check the current branch: `git branch --show-current`
- If the current branch already matches the ticket ID (contains the ticket ID string), skip worktree creation and work directly in the current directory. Tell the user you're working in-place on the existing branch.
- Otherwise, create a worktree so the user's current branch is never affected:
  - Check if a branch already exists for this ticket: `git branch -a --list "*$ARGUMENTS*"`
  - Create the worktree under `~/Code/dump/worktrees/`, in a directory named after the ticket (`mkdir -p` it first):
    - If a branch exists: `git worktree add ~/Code/dump/worktrees/{TICKET_ID} {BRANCH_NAME}`
    - If no branch exists: `git worktree add -b {TICKET_ID} ~/Code/dump/worktrees/{TICKET_ID} $(git symbolic-ref refs/remotes/origin/HEAD --short)`
  - Tell the user where the worktree was created

### 4. Examine the Codebase
- Based on the ticket description, identify which files and modules are relevant in the worktree
- Read the relevant source files to understand the current state
- Note any related tests that exist

### 5. Create Implementation Plan
- Break the ticket into concrete implementation steps
- Each step should reference specific files and what changes are needed
- Present the plan to the user and **wait for approval** before proceeding

### 6. Implement
- Execute the approved plan step by step in the worktree
- If working in a worktree, all file reads, edits, writes, and shell commands MUST use the worktree path, not the original repo path
- Follow the project conventions in its AGENTS.md or CLAUDE.md
- Make incremental progress - don't try to change everything at once
- Pause after each major step to let the user review and discuss before continuing

### 7. Lint & Test
- Run the project's lint and typecheck commands (from its AGENTS.md, CLAUDE.md, or package scripts) and fix violations without suppressing rules
- Run the existing related tests with the project's test command
- Write new tests for any new behavior introduced
- Run the full unit test suite one final time to confirm no regressions

### 8. Suggest Commit Message
- Draft a commit message based on all changes made
- Subject line: imperative mood, 50 chars or less, summarize the change
- Body: explain WHY the change was made, not what - the diff shows what
- Present the message to the user for review

### 9. Summary
- Print a summary of all changes made (files modified/created, tests added)
- If working in a worktree, remind the user of the worktree location so they can navigate to it
- Do NOT commit or push - wait for the user to explicitly ask
- If working in a worktree, do NOT remove it - the user will manage its lifecycle
