---
name: review-pr
description: Review a pull request by branch name - finds the PR, checks it out in a worktree, and performs a thorough code review. Use when the user says "review PR", "review this branch", "check the PR for", or wants feedback on a pull request.
---

Review the pull request for branch: $ARGUMENTS

### Step 1: Find the PR (inline)
- Use `gh pr list --head "$ARGUMENTS" --json number,title,url,baseRefName,headRefName,body` to find the PR associated with the branch
- If no PR is found, check if the branch exists with `git branch -a --list "*$ARGUMENTS*"` and report back
- Print the PR number, title, and URL for the user

### Step 2: Launch background reviewer agent
Use the Agent tool to spawn the `reviewer` agent with `run_in_background: true` and `isolation: "worktree"`. Pass it the PR number, branch name, URL, and the following task:

> Review PR #{NUMBER} on branch `{BRANCH}`.
>
> 1. Fetch PR details: `gh pr view {NUMBER} --json title,body,commits,files,additions,deletions,reviews,comments`
> 2. Look for a Jira ticket ID in the branch name or PR title/description (patterns like `PROJ-123`, `[PROJ-123]`). If found, use the Jira MCP tool to fetch the ticket details (summary, description, acceptance criteria, status). These are the source of truth for what the PR should accomplish.
> 3. Get the diff: `gh pr diff {NUMBER}`
> 4. Read each changed file in the worktree for full context, not just the diff. For large PRs, prioritize new files first, then files with the most changes.
> 5. Review the code using your standard review focus areas.
> 6. Compare the actual changes against the PR description and Jira ticket (if found). Check for completeness, scope creep, drift, and missing acceptance criteria.
> 7. Return your findings in your standard review format.

### Step 3: Inform the user
Tell the user the review is running in the background and they can keep working. When the reviewer agent completes, relay the full review results.
