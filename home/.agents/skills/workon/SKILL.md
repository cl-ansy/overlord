---
name: workon
description: Work on a Jira ticket - fetches details, checks the ticket still holds, sets up a worktree, then plans and implements with approval gates. Runs inline by default; "/workon delegate TICKET" hands the ticket to a background workon-orchestrator that manages several tickets at once, "/workon manage" turns the current window into a console for it, and "/workon feedback TICKET" has the agents address review notes and PR comments. Also status/approve/revise/drop/stop. Use when the user says "work on TICKET-123", "pick up this ticket", or references a Jira issue to implement.
---

Work on Jira ticket: $ARGUMENTS

Parse the arguments as `[command] [TICKET] [repo] [notes]`. A bare ticket key runs **inline mode** below, in this session, with no orchestrator. Commands `delegate`, `manage`, `status`, `approve`, `revise`, `feedback`, `drop`, `stop` are **orchestrator mode**, at the end. `list` (or `help`, or no arguments) prints the command reference and nothing else.

### list
Print exactly this and stop; don't start or contact the orchestrator:

```
/workon TICKET                     work the ticket here, in this session (no orchestrator)

/workon delegate TICKET [repo]     hand the ticket to the background manager
/workon manage                     turn this window into a console; then type commands bare
/workon status                     every delegated ticket: stage, waiting on, worktree
/workon approve TICKET             approve the plan (or proceed on a Partly valid verdict)
/workon revise TICKET <notes>      redo the plan, or one more fix round on a READY ticket
/workon feedback TICKET [notes]    address your notes plus unresolved PR review comments
/workon drop TICKET                stop tracking the ticket; the worktree stays
/workon stop                       manager writes state and exits; tickets resume later
/workon list                       this

repo: a directory name under ~/Code or a path; needed when this window isn't in the repo.
In manage mode, omit "/workon" and the ticket when only one ticket is waiting on you.
```

## Inline mode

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
  - Create the worktree in a sibling directory named after the ticket:
    - If a branch exists: `git worktree add ../{TICKET_ID} {BRANCH_NAME}`
    - If no branch exists: `git worktree add -b {TICKET_ID} ../{TICKET_ID} $(git symbolic-ref refs/remotes/origin/HEAD --short)`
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

## Orchestrator mode

A background `workon-orchestrator` agent manages delegated tickets: the same validate, plan, build, test and review steps as above, run by subagents with a review-fix loop, several tickets at once, one build per repo at a time. The gates are the same two: plan approval and the final result. This skill starts it, forwards commands, and relays its reports. Nothing is committed or pushed by anyone but the user.

### Ensuring the manager is live
`ListAgents`. If no agent named `workon-orchestrator` is live, spawn one: `subagent_type: "workon-orchestrator"`, `name: "workon-orchestrator"`, prompt `You manage delegated /workon tickets for this session. Reload ~/.claude/workon/index.json if it exists and resume any ticket that was mid-stage. Then: <the command below>`. Otherwise `SendMessage` the command to it.

### Resolving the repo for a ticket
In order: an explicit `[repo]` argument (a path, or a directory name under `~/Code`); else `git rev-parse --show-toplevel` from the current directory; else, if the ticket is already in `~/.claude/workon/index.json`, its recorded repo; else ask the user. Never guess from the ticket text.

### delegate TICKET [repo]
- Command: `start TICKET repo=<root>`.
- Tell the user it's running in the background and stop. Reports arrive as messages from the agent: the validation verdict (if not Valid), the plan to approve, and the final result. Relay each in full when it lands; don't predict results.

### manage
Console mode, for a dedicated window. Ensure the manager is live, send `status`, relay it, then tell the user this window now takes orchestrator commands directly. From then on, until the user says otherwise, read each of their messages in this session as a command:
- a ticket key, optionally followed by a repo → `delegate`
- `approve [TICKET]`, `revise [TICKET] <notes>`, `feedback [TICKET] [notes]`, `drop [TICKET]`, `status`, `stop` → the matching command. When the ticket is omitted and exactly one ticket is waiting on the lead, use it; otherwise ask which.
- anything else → ask whether it's a command for the manager or a question, unless it clearly is one (e.g. "looks good, go ahead on PROJ-1735" is `approve PROJ-1735`).
Relay every report from the manager in full as it lands, starting your reply with the report's headline line unchanged; the desktop notification shows only the first line of your message. Keep replies short; this window is a console, not a conversation.

### status
Command `status`; relay. If no manager is live, say so and list `~/.claude/workon/index.json` if it exists.

### approve TICKET, revise TICKET <notes>, drop TICKET
Forward as `approve TICKET`, `revise TICKET <notes>`, `drop TICKET`. Relay the reply. Natural-language approvals ("looks good, go ahead on PROJ-1735") count; turn them into the command.

### feedback TICKET [notes]
For a ticket at READY (or dropped) whose code the user has reviewed, or whose PR has review comments. Forward as `feedback TICKET <notes>`. The manager combines the notes with unresolved review threads on the ticket's open PR, has `dev` address each one (or explain why it's wrong), re-runs tests and review, and reports back with what was done per thread. Replying on GitHub and resolving threads stays with the user.

### stop
Command `stop`. The manager writes state and exits. Delegated tickets keep their worktrees and resume from `index.json` the next time any orchestrator command runs.
