---
name: standup
description: Generate a standup update from Jira activity and git history. Use when the user asks for a standup, daily update, or status summary.
disable-model-invocation: true
---

Generate a standup update.

Follow these steps:

### 1. Gather Jira Activity
- Use the Jira MCP tool to search for issues assigned to the current user that are in progress or were recently updated (last 2 days)
- For each ticket, extract: ticket ID, summary, status, and any recent comments or status transitions

### 2. Gather Git Activity
- Run `git log --all --author=$(git config user.email) --since="2 days ago" --oneline --decorate` to find recent commits across all branches
- Run `git worktree list` to identify any active worktrees (indicating in-progress work)
- For each active branch/worktree, summarize what changed: `git log --oneline -5 {branch}`

### 3. Identify Blockers
- Check for any tickets with "blocked" status or blocker-type links in Jira
- Note any failing tests or lint issues in active worktrees by checking recent command output if available

### 4. Format the Standup
Present a clean standup in this format:

```
**Yesterday**
- {ticket ID}: {what was accomplished} ({branch name})

**Today**
- {ticket ID}: {what's planned next based on ticket status and remaining work}

**Blockers**
- {any blockers, or "None"}
```

- Keep each bullet to one concise line
- Link ticket IDs where possible
- If there's no activity in the last 2 days, say so and list current in-progress tickets instead
