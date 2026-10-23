---
name: review
description: Review a pull request by branch name - finds the PR, checks it out in a worktree, and performs a thorough code review. Use when the user says "review PR", "review this branch", "check the PR for", or wants feedback on a pull request.
---

Review the pull request for branch: $ARGUMENTS

### GitHub access
Use the GitHub MCP (`mcp__github__*`) for every GitHub call, not the `gh` CLI. `gh` fails TLS verification against github.example.com inside the sandbox and needs the sandbox disabled, which stalls unattended runs. Git commands against the local repo (`git remote`, `git diff`, `git checkout`) are fine.
- If a call returns `Missing user context in authorization header`, call `mcp__github__eiam_login` once (environment `prod`) and retry.
- Fall back to `gh` only if the MCP is unavailable, and tell the user that is what happened.

### Step 1: Find the PR (inline)
- Determine the repo owner and name from `git remote get-url origin` (e.g. `git@github.example.com:acme/api.git` is owner `acme`, repo `api`)
- Call `mcp__github__list_pull_requests` with `owner`, `repo`, `head: "{OWNER}:$ARGUMENTS"`, `state: "all"` to find the PR associated with the branch. If that returns nothing, retry with `mcp__github__search_pull_requests` using `repo:{OWNER}/{REPO} head:$ARGUMENTS`.
- If no PR is found, check if the branch exists with `git branch -a --list "*$ARGUMENTS*"` and report back
- Print the PR number, title, and URL for the user

### Step 2: Launch background reviewer agent
Create the review checkout yourself first, under `~/Code/dump/worktrees/` (`mkdir -p` it), detached at the PR head, so there is no branch to clean up. `isolation: "worktree"` builds from the session's own directory, so don't use it:

```
git fetch origin pull/{NUMBER}/head
git worktree add --detach ~/Code/dump/worktrees/review-{REPO}-{NUMBER} FETCH_HEAD
```

Confirm `git -C {CHECKOUT_PATH} rev-parse HEAD` matches the PR head SHA from `pull_request_read` (`method: "get"`). If creating it fails, report the exact error and stop.

Use the Agent tool to spawn the `reviewer` agent, without `isolation`. Subagents run in the background. Pass it the PR number, branch name, URL, repo owner, repo name and `{CHECKOUT_PATH}` (the absolute path of the checkout), and the following task:

> Review PR #{NUMBER} on branch `{BRANCH}`.
>
> 1. The PR head is checked out, detached, at `{CHECKOUT_PATH}`. Read files from there with absolute paths. Do not modify anything or run git commands that change it.
> 2. Fetch PR details with `mcp__github__pull_request_read` (`method: "get"`, owner `{OWNER}`, repo `{REPO}`, pullNumber `{NUMBER}`). Use the MCP for all GitHub calls, not the `gh` CLI (it fails TLS against github.example.com in the sandbox).
> 3. Look for a Jira ticket ID in the branch name or PR title/description (patterns like `PROJ-123`, `[PROJ-123]`). If found, use the Jira MCP tool to fetch the ticket details (summary, description, acceptance criteria, status). These are the source of truth for what the PR should accomplish.
> 4. Get the diff with `mcp__github__pull_request_read` (`method: "get_diff"`). Use `method: "get_files"` for the changed-file list.
> 5. Read each changed file in the checkout for full context, not just the diff. For large PRs, prioritize new files first, then files with the most changes.
> 6. Review the code using your standard review focus areas.
> 7. Compare the actual changes against the PR description and Jira ticket (if found). Check for completeness, scope creep, drift, and missing acceptance criteria.
> 8. Return your findings in your standard review format.

### Step 3: Inform the user
Tell the user the review is running in the background and they can keep working. When the reviewer agent completes, remove the checkout (`git worktree remove --force {CHECKOUT_PATH}`, then `git worktree prune`) and relay the full review results.

### Step 4: Hand-off prompt
After the review, give a prompt the user can paste to an agent working on the PR, in a single fenced code block so `/copy` can grab it. The receiving agent has none of this conversation, so the prompt must stand alone:
- PR number, URL, branch, and Jira ticket (if any)
- Every finding worth acting on, most severe first, each with `file:line`, the defect, the concrete failure scenario, and the suggested fix. Drop "Looks Good" items. Include requirement gaps (e.g. PR body claims that need correcting) and missing tests.
- Note which findings you or the reviewer verified and which are unverified claims
- Tell the agent to verify each finding against the code before fixing, and to push back with reasoning rather than fix one it finds wrong
- Tell it to add tests for each fix, run lint, typecheck, and the affected tests, and not to commit or push

### Step 5: Draft the PR review (do not post yet)
Draft a review of the findings worth raising on the PR itself, show it to the user, and post only after they approve. Never post on the first pass, and never post without an explicit go-ahead in the user's own words.

Present the draft as:
- A short review body (one or two sentences, no findings in it)
- One inline comment per finding, each labeled with the `file:line` it will anchor to
- The event type (COMMENT, REQUEST_CHANGES or APPROVE) and a recommendation. Ask which one if the user hasn't said.

Placement:
- Inline comments only anchor on lines inside the PR diff. Check the patch hunks (`mcp__github__pull_request_read` with `method: "get_files"`) and use the new-side line numbers. If the defect lives on a line outside the diff, anchor to the nearest changed line that triggers it and name the real line in the comment text.
- Findings with no line (PR body claims, missing tests) go in the review body only if the user wants them there; otherwise leave them for the hand-off prompt.
- Default to blockers only. Add suggestions only if the user asks.

Wording, in the user's voice (see global Voice rules):
- Warm and direct, framed as my own read ("I'm a bit confused about...", "My worry is...", "What do you think about..."). Say what's wrong, the failure scenario, and a suggested fix, and say plainly when something is unverified.
- No demands or verdicts ("things I'd want fixed", "must", "needs to"). Ask or suggest instead.
- No em dashes. No LLM attribution, signature or "Generated with" lines anywhere in the review.
- Concise: a short paragraph per comment.

Posting (after approval):
- Build one review from the approved draft with `mcp__github__pull_request_review_write`, so the inline comments ride on the same review as the body instead of landing as a body-only review:
  1. `method: "create"` with owner, repo, pullNumber and `commitID` (the PR head SHA from `pull_request_read` `method: "get"`), and NO `event`. That makes a pending review only you can see.
  2. `mcp__github__add_comment_to_pending_review` once per inline comment: `path`, `body`, `subjectType: "LINE"`, `line` (new-side), `side: "RIGHT"`.
  3. `method: "submit_pending"` with the approved `body` and `event`.
- If any comment fails to attach, run `method: "delete_pending"` and report the error. Do not submit a partial review.
- A submitted review cannot be deleted, so get the wording right in the draft. Confirm afterward with `pull_request_read` `method: "get_reviews"` that the review landed, and report its URL.
