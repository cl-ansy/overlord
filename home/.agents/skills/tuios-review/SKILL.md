---
name: tuios-review
description: Review one pull request in a visible tuios pane. Finds the PR, checks its head out on a local review/<n> branch under ~/Code/dump/worktrees/, starts a reviewer agent in a tuios pane you can watch and type into, waits for it, shows the draft, asks for a decision through the tuios Inbox, and posts only on an explicit answer. Use when the user says "tuios review", "review this PR in a pane", or wants the pane-based version of /review. Needs tuios 0.10+ with the claude-code integration installed.
---

Review a pull request in a tuios pane: $ARGUMENTS

The argument is a branch name, a PR URL, or `org/repo#n`. The reviewer runs in a session of its own under the `review` space; this session starts it, waits, and relays. Nothing is posted without an Inbox answer.

Shared references, read them first:
- `~/.agents/skills/tuios-review/references/reviewer-prompt.md`: what the reviewer pane is told.
- `~/.agents/skills/tuios-review/references/draft-and-post.md`: draft format, voice, the gate, posting, cleanup.
- `~/.claude/orchestrator-rules.md`, section "Worktree hygiene": where review checkouts live and how they are removed.

GitHub calls from this session go through the `github` MCP server when its tools are loaded, and the `gh` CLI otherwise (it's excluded from the sandbox only when the whole command is `gh`, so run it with no `cd`, pipe or redirect, and shape output with `--json` and `--jq`). If an MCP call fails with an auth error and the server offers a login tool, call it once and retry. `tuios` calls from this session need the daemon socket allowed in the sandbox (`sandbox.network.allowUnixSockets` in `~/.claude/settings.json`); if `tuios ls` says `Permission denied connecting to the TUIOS daemon socket`, stop and say so.

### 1. Find the PR
- `org/repo#n` or a PR URL: use it directly.
- A branch name: `git remote get-url origin` for owner and repo, then `mcp__github__list_pull_requests` with `head: "{OWNER}:{BRANCH}"`, `state: "all"`; fall back to `search_pull_requests` with `repo:{OWNER}/{REPO} head:{BRANCH}`.
- `pull_request_read` `method: "get"` for title, state, draft, author, head SHA. A closed or draft PR: say so and stop unless the user insists.
- Look for a Jira key in the branch, title or body (`PROJ-123`).
- Print number, title and URL.

### 2. Check out the head and start the reviewer pane
Paths: `DRAFT=~/Code/overlord/state/review/drafts/<org>-<repo>-<n>-<shortsha>.md`, `REPORT` the same with `.report.md`, `CHECKOUT=~/Code/dump/worktrees/review-<repo>-<n>`. `mkdir -p` both parent directories. This session waits on the pane directly.

If `~/Code/<repo>` exists and its `origin` names `<org>/<repo>`:

```sh
git -C ~/Code/<repo> fetch origin pull/<n>/head
git -C ~/Code/<repo> worktree add -B review/<n> "$CHECKOUT" FETCH_HEAD
git -C "$CHECKOUT" rev-parse HEAD        # must equal the head SHA from step 1
```

If the checkout already exists, a review of this PR is open or was left behind: say so and offer `tuios attach review-<repo>-<n>` or removing it. If creating it fails, fall back to MCP-only (`CHECKOUT_PATH=none`, `--cwd ~`) and say so.

Give the reviewer a session of its own, filed under the `review` space so it sits with the other reviews in the sidebar:

```sh
tuios start-agent claude --name reviewer -s review-<repo>-<n> --cwd "$CHECKOUT" --grants read,write --prompt '<reviewer prompt>' -- --model fable
tuios set-session-space -s review-<repo>-<n> review
tuios set-session-name -s review-<repo>-<n> '<repo>#<n>'
tuios wait-for agent-state -s review-<repo>-<n> -w reviewer --until done,idle,errored,needs_input --timeout 1200000
```

`start-agent` creates the session and prints `ready` once the prompt is taken; a non-zero exit with "is not ready" means a first-run question in that pane (trusting the folder), which the user answers in the pane or the Inbox. Tell the user the session name and that `tuios attach review-<repo>-<n>` from a terminal shows it.

### 3. Wait and collect
When the wait returns with `needs_input`, the reviewer is blocked on a permission or question. Say which pane, and that the Inbox (prefix `i`) answers it; do not answer it yourself. Wait again after the user has.

Read `$DRAFT` and `$REPORT`. If the draft is missing, read the pane with `tuios agent-log -s review-<repo>-<n> -w reviewer --recap` and `capture-pane --scrollback --lines 80`, report what happened, clean up, and stop.

### 4. Decide
Print the draft (body, each inline comment with its `file:line`, the verdict). Then follow "The gate" in `draft-and-post.md` (the reviewer has already mailed the draft to `human`): `ask-human` with `post`, `approve`, `request-changes`, `comment`, `skip`. On exit 2, tell the user the question is waiting in the Inbox, and continue when they answer there or here in their own words.

### 5. Post and clean up
Follow "Posting" and "After the decision" in `draft-and-post.md`. Report the review URL, or that the PR was skipped. After a post the reviewer session stays open; nothing here watches for the merge, so tell the user to close it with `tuios kill-session review-<repo>-<n>` and remove the checkout when the PR is done (the `tuios-review-orchestrator` does this itself). Then give the hand-off prompt for whoever is fixing the PR: the report's findings, most severe first, each with `file:line`, defect, failure scenario, suggested fix, verified or not, in one fenced block.
