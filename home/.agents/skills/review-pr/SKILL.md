---
name: review-pr
description: Review a pull request by branch name - finds the PR, checks it out in a worktree, and performs a thorough code review. Use when the user says "review PR", "review this branch", "check the PR for", or wants feedback on a pull request.
---

Review the pull request for branch: $ARGUMENTS

### Step 1: Find the PR (inline)
- Determine the repo owner and name from `git remote get-url origin`
- Run `gh pr list --head $ARGUMENTS --state all --json number,title,url,state,author,body` to find the PR associated with the branch. For enterprise hosts, `gh` auto-detects the host from the remote (assuming `gh auth login --hostname github.example.com` has been completed).
- If no PR is found, check if the branch exists with `git branch -a --list "*$ARGUMENTS*"` and report back
- Print the PR number, title, and URL for the user

### Step 2: Launch background reviewer agent
Use the Agent tool to spawn the `reviewer` agent with `isolation: "worktree"`. Subagents run in the background. Pass it the PR number, branch name, URL, repo owner, and repo name, and the following task:

> Review PR #{NUMBER} on branch `{BRANCH}`.
>
> 1. First, check which branch the worktree is on by running `git branch --show-current`. If it is not `{BRANCH}`, run `git checkout {BRANCH}` to switch to the PR branch. This is critical - the worktree may start on the default branch, and you need to be on the PR branch to read the correct file contents.
> 2. Fetch PR details with `gh pr view {NUMBER} --json title,body,author,state,baseRefName,headRefName,additions,deletions,changedFiles`
> 3. Look for a Jira ticket ID in the branch name or PR title/description (patterns like `PROJ-123`, `[PROJ-123]`). If found, use the Jira MCP tool to fetch the ticket details (summary, description, acceptance criteria, status). These are the source of truth for what the PR should accomplish.
> 4. Get the diff with `gh pr diff {NUMBER}`
> 5. Read each changed file in the worktree for full context, not just the diff. For large PRs, prioritize new files first, then files with the most changes.
> 6. Review the code using your standard review focus areas.
> 7. Compare the actual changes against the PR description and Jira ticket (if found). Check for completeness, scope creep, drift, and missing acceptance criteria.
> 8. Return your findings in your standard review format.

### Step 3: Inform the user
Tell the user the review is running in the background and they can keep working. When the reviewer agent completes, relay the full review results.
