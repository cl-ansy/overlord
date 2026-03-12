---
name: review-pr
description: Review a pull request by branch name - finds the PR, checks it out in a worktree, and performs a thorough code review. Use when the user says "review PR", "review this branch", "check the PR for", or wants feedback on a pull request.
---

Review the pull request for branch: $ARGUMENTS

### Step 1: Find the PR (inline)
- Use `gh pr list --head "$ARGUMENTS" --json number,title,url,baseRefName,headRefName,body` to find the PR associated with the branch
- If no PR is found, check if the branch exists with `git branch -a --list "*$ARGUMENTS*"` and report back
- Print the PR number, title, and URL for the user

### Step 2: Launch background review agent
Use the Agent tool with `run_in_background: true` and `isolation: "worktree"` to spawn a background agent. Pass it the PR number, branch name, and URL you found in step 1. Give it the following task:

---

Review the pull request for branch `{BRANCH}` (PR #{NUMBER}).

Follow these steps in order:

#### 1. Gather PR Context
- Fetch PR details: `gh pr view {NUMBER} --json title,body,commits,files,additions,deletions,reviews,comments`
- Note the base branch, number of commits, and files changed
- Read the PR description for stated intent and context
- Extract the PR's stated goals, acceptance criteria, and scope from the description

#### 2. Gather Jira Context (if available)
- Look for a Jira ticket ID in the branch name or PR title/description (patterns like `PROJ-123`, `[PROJ-123]`, etc.)
- If found, use the Jira MCP tool to fetch the ticket details: summary, description, acceptance criteria, and status
- Note the ticket's acceptance criteria and expected behavior - these are the source of truth for what the PR should accomplish
- If no ticket is found, skip this step and rely on the PR description alone

#### 3. Review the Changes
- Get the diff: `gh pr diff {NUMBER}`
- Read each changed file in the worktree to understand full context, not just the diff
- For large PRs, prioritize: new files first, then modified files with the most changes

Focus on:

1. **Correctness** - logic errors, edge cases, off-by-ones, null/undefined issues
2. **Types** - missing or overly broad TypeScript types, unsafe casts
3. **Error handling** - unhandled rejections, missing try/catch at boundaries, swallowed errors
4. **Security** - injection risks, exposed secrets, unsafe input handling, insecure defaults
5. **Complexity** - unnecessary abstractions, duplicated logic, functions doing too much
6. **Naming** - ambiguous names, misleading variable/function names
7. **Tests** - are new behaviors tested? Are existing tests updated for changed behavior?

#### 4. Verify Against Requirements
Compare the actual code changes against the stated intent from the PR description and Jira ticket (if found):

- **Completeness** - does the code address everything described in the PR body and Jira acceptance criteria? Flag anything claimed but not implemented.
- **Scope creep** - does the code change anything not mentioned in the requirements? Flag undocumented changes.
- **Drift** - does the implementation match the described approach, or has it diverged? Note any discrepancies.
- **Missing acceptance criteria** - are there Jira acceptance criteria that have no corresponding code or test? List them explicitly.

#### 5. Format the Review

Return your findings in this exact format:

**Requirements Gap**
Mismatches between stated intent (PR description / Jira ticket) and the actual implementation. What's missing, what's extra, what diverged.

**Critical**
Issues that must be fixed before merging (bugs, security, broken types). Reference specific files and lines.

**Suggestions**
Improvements worth considering but not blocking.

**Looks Good**
What's well done - be specific, not just "good job".

End with a final summary: PR URL, Jira ticket (if found), verdict (approve / request changes / comment), and top action items.

Be direct. Skip praise for mediocre code. If something is wrong, say exactly what and why.

---

### Step 3: Inform the user
Tell the user the review is running in the background and they can keep working. When the agent completes, relay the full review results.
