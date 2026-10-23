---
name: tuios-review
description: Review one pull request in a visible tuios pane. Finds the PR, starts a reviewer agent in its own tuios worktree session (or an MCP-only pane when there is no local clone), waits for it, shows the draft, asks for a decision through the tuios Inbox, and posts only on an explicit answer. Use when the user says "tuios review", "review this PR in a pane", or wants the pane-based version of /review. Needs tuios 0.10+ with the claude-code integration installed.
---

Review a pull request in a tuios pane: $ARGUMENTS

The argument is a branch name, a PR URL, or `org/repo#n`. The reviewer runs in a pane you can watch and type into; this session only starts it, waits, and relays. Nothing is posted without an Inbox answer.

Shared references, read them first:
- `~/.agents/skills/tuios-review/references/reviewer-prompt.md`: what the reviewer pane is told.
- `~/.agents/skills/tuios-review/references/draft-and-post.md`: draft format, voice, the gate, posting, cleanup.

GitHub calls from this session go through the GitHub MCP, never `gh` (TLS fails in the sandbox). `tuios` calls from this session need the daemon socket allowed in the sandbox (`sandbox.network.allowUnixSockets` in `~/.claude/settings.json`); if `tuios ls` says `Permission denied connecting to the TUIOS daemon socket`, stop and say so.

### 1. Find the PR
- `org/repo#n` or a PR URL: use it directly.
- A branch name: `git remote get-url origin` for owner and repo, then `mcp__github__list_pull_requests` with `head: "{OWNER}:{BRANCH}"`, `state: "all"`; fall back to `search_pull_requests` with `repo:{OWNER}/{REPO} head:{BRANCH}`.
- `pull_request_read` `method: "get"` for title, state, draft, author, head SHA. A closed or draft PR: say so and stop unless the user insists.
- Look for a Jira key in the branch, title or body (`PROJ-123`).
- Print number, title and URL.

### 2. Start the reviewer pane
Paths: `DRAFT=~/.claude/review-watch/drafts/<org>-<repo>-<n>-<shortsha>.md`, `REPORT` the same with `.report.md`. `mkdir -p` the directory.

Pick the mode:
- **worktree** when `~/Code/<repo>` exists and its `origin` names `<org>/<repo>`:
  ```sh
  tuios worktree new pr-<n> --repo ~/Code/<repo> --base origin/<default branch> --name review-<repo>-<n> --agent claude --detach --json
  tuios ask-agent -s review-<repo>-<n> --timeout 1200000 '<reviewer prompt>'
  ```
  `worktree new` prints the session name and path. Run the `ask-agent` in the background of this session's thinking: it returns when the reviewer's turn ends, up to 20 minutes.
- **mcp-only** otherwise:
  ```sh
  tuios start-agent claude --name review-<repo>-<n> -s reviews --cwd ~ --prompt '<reviewer prompt>' -- --model opus
  tuios wait-for agent-state -s reviews -w review-<repo>-<n> --until done,idle,errored,needs_input --timeout 1200000
  ```

A session name that already exists means a review of that PR is running or was left open; say so, and offer to attach to it (`tuios attach <session>`) or remove it (`tuios worktree rm <session> --force`).

Tell the user the pane name and that they can watch it with `tuios attach <session>` from a terminal.

### 3. Wait and collect
When the wait returns: if the state is `needs_input`, the reviewer is blocked on a permission or question. Say which pane, and that the Inbox (prefix `i`) answers it; do not answer it yourself. Wait again after the user has.

Read `$DRAFT` and `$REPORT`. If the draft is missing, read the pane with `tuios agent-log -s <session> --recap` and `capture-pane --scrollback --lines 80`, report what happened, and stop.

### 4. Decide
Print the draft (body, each inline comment with its `file:line`, the recommended event). Then follow "The gate" in `draft-and-post.md`: mail the draft to `human`, `ask-human` with `post`, `request-changes`, `comment`, `skip`. On exit 2, tell the user the question is waiting in the Inbox, and continue when they answer (in the Inbox, or by telling you here in their own words).

### 5. Post and clean up
Follow "Posting" and "After the decision" in `draft-and-post.md`. Report the review URL, or that the PR was skipped. Then give the hand-off prompt for whoever is fixing the PR: the report's findings, most severe first, each with `file:line`, defect, failure scenario, suggested fix, verified or not, in one fenced block.
