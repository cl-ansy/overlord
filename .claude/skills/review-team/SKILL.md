---
name: review-team
description: Heavyweight PR review using a 5-teammate team (correctness, conventions, tests, scope, simplicity) plus a devil's-advocate rebuttal pass. Invoke ONLY when the user explicitly runs `/review-team` or says "review team", "team review", or "multi-agent review". Do NOT use for generic "review PR" / "review this branch" / "check the PR" requests, those go to the lighter review-pr skill.
---

Review the pull request for branch: $ARGUMENTS

You (the lead) drive this entire flow. You create one shared worktree for the review, hand it to every teammate, wait for their findings, then synthesize a single review. Teammates are read-only specialists. Do not let any teammate mutate the worktree, commit, or push.

### Step 1: Find the PR (inline)
- Determine the repo host, owner, and name from `git remote get-url origin`.
- Try `mcp__github__list_pull_requests` first with `head: "{OWNER}:{BRANCH}"`. This is the preferred path for all hosts.
- If that tool errors because the host is not reachable (for example an enterprise GitHub host like `github.example.com` that the default MCP server is not configured for), fall back to `gh` CLI via Bash: `gh pr list --head $ARGUMENTS --state all --json number,title,url,state,author,body`. Do not skip the MCP call based on hostname, let it fail first.
- If no PR is found, check if the branch exists with `git branch -a --list "*$ARGUMENTS*"` and report back, then stop.
- Print the PR number, title, and URL for the user.

### Step 2: Create one shared review worktree
The teammates will all read from this same worktree, so do this once, before spawning any of them. Do NOT use `isolation: "worktree"` on the teammates themselves, that would give each teammate its own worktree and quadruple the fetch cost.

1. Pick a worktree path under the repo's `.claude/worktrees/`: `WORKTREE_PATH=.claude/worktrees/review-pr-{BRANCH_SLUG}-{SHORT_RANDOM}`. `BRANCH_SLUG` is the branch name with `/` replaced by `-`.
2. `git fetch origin {BRANCH}` to make sure you have the PR ref locally.
3. `git worktree add {WORKTREE_PATH} {BRANCH}` to create the shared worktree on the PR branch.
4. If the `git worktree add` fails (branch already checked out somewhere, stale worktree entry, etc.), run `git worktree prune` and retry once. If it still fails, report the exact error and stop, do not improvise.

Remember `{WORKTREE_PATH}`. You pass it to every teammate and you delete it in Step 6.

### Step 3: Gather shared context (inline)
Gather this context once so every teammate gets the same briefing:

1. PR details: `mcp__github__pull_request_read` method `get`. Fall back to `gh pr view {NUMBER} --json title,body,author,state,baseRefName,headRefName,additions,deletions,changedFiles`.
2. Jira ticket: look for a ticket ID in the branch name or PR title/description (patterns like `PROJ-123`, `[PROJ-123]`). If found, fetch via the available Jira MCP tool. Capture summary, description, acceptance criteria, status. If the fetch fails, note "Jira unavailable" and proceed.
3. Changed-files list: `mcp__github__pull_request_read` method `get_files`, or `gh pr view {NUMBER} --json files`.
4. Base branch: read from the PR response (usually `master` or `main`).

Hold these verbatim for Step 4.

### Step 4: Spawn the 5-teammate review team
Create a 5-teammate team using the default teammate behavior for this installation (do not override `teammateMode` or backend). Every teammate must be spawned with `subagent_type: "team-reviewer"` - that agent is purpose-built for this flow (read-only tools plus SendMessage, no prescribed solo-review output format). Do NOT use `reviewer`, that agent lacks SendMessage access and crashes the tmux harness when it tries to deliver findings. The five roles:

- **Correctness** — logic bugs, race conditions, error handling, edge cases, security, data loss, API misuse.
- **Conventions** — repo conventions from CLAUDE.md, naming, file organization, patterns that diverge from the rest of the codebase, style.
- **Tests** — test coverage, test quality, missing cases, over-mocking, hand-crafted fixtures where generators exist, integration vs unit choice.
- **Scope** — does the PR match the ticket's acceptance criteria, is there scope creep, are there drive-by changes that should be separate, does the PR description match the actual changes.
- **Simplicity** — unnecessary abstractions, dead code, premature flexibility for hypothetical futures, things that could be three lines but are thirty, wrappers around stdlib for no reason, half-finished implementations.

Every teammate gets the same prompt template below, with `{ROLE}` and `{ROLE_SPECIFIC_FOCUS}` substituted. Every teammate gets the **same `{WORKTREE_PATH}`**.

> You are the **{ROLE}** reviewer on a team reviewing PR #{NUMBER} on branch `{BRANCH}` in repo `{OWNER}/{REPO}` on host `{HOST}`. Four other teammates are covering the other focus areas in parallel. A sixth teammate (devil's-advocate) will run after all five of you return, to argue against your findings - so write findings that hold up to a rebuttal. Stay in your lane.
>
> **Read-only.** You share one git worktree with the other teammates. Do NOT run `git checkout`, `git reset`, `git stash`, `git commit`, `git push`, or any command that mutates working-tree state. Do NOT run `npm install`, `yarn`, or build commands, the worktree is for reading, not executing. If you need to see the diff, use `git diff {BASE_BRANCH}...HEAD` (read-only). The lead owns the worktree lifecycle.
>
> **Worktree path:** `{WORKTREE_PATH}`. You are already on branch `{BRANCH}` in this worktree, no checkout needed.
>
> **IMPORTANT: how to target the worktree.** Do NOT prefix commands with `cd {WORKTREE_PATH} && ...`. The `cd && ...` compound form defeats the user's Bash permission allowlist (matching is keyed on the first token) and triggers a prompt for every otherwise-allowed command. Instead, keep the real command as the first token and point it at the worktree directly:
> - `git`: use `git -C {WORKTREE_PATH} <subcommand>` (e.g. `git -C {WORKTREE_PATH} diff {BASE_BRANCH}...HEAD`).
> - `ls`, `cat`, `rg`, `grep`, `find`, `wc`, etc.: pass the absolute path as an argument (e.g. `rg "pattern" {WORKTREE_PATH}/src`, `ls {WORKTREE_PATH}/src/...`).
> - Prefer dedicated tools over shell where possible: `Read` with an absolute path inside `{WORKTREE_PATH}`, `Glob`/`Grep` with the `path` parameter set to `{WORKTREE_PATH}`.
> Only use `cd {WORKTREE_PATH} && ...` as a last resort if no per-tool absolute-path option exists, and expect a permission prompt when you do.
>
> **Your focus:** {ROLE_SPECIFIC_FOCUS}
>
> **Shared context (gathered by the lead, identical across teammates):**
> - PR title: {TITLE}
> - PR description: {BODY}
> - Jira ticket: {JIRA_SUMMARY_OR_"none found"}
> - Acceptance criteria: {JIRA_AC_OR_"n/a"}
> - Changed files: {FILE_LIST}
> - Base branch: {BASE_BRANCH}
>
> **Steps:**
> 1. Read the project's CLAUDE.md at `{WORKTREE_PATH}/CLAUDE.md` so you understand repo-specific conventions.
> 2. Read the changed files relevant to your focus. Skim the others. Prioritize new files, then files with the most changes.
> 3. Review within your lane only. Do not critique things the other teammates own.
>
> **Output contract (read before starting):** You are running as a Teammate, not an Agent subagent. The lead cannot see your plain-text output. Deliver your findings by calling `SendMessage` with `to: "team-lead"` and the findings list as the `message` content, in the format at the bottom of this prompt. Do this exactly once, as your last action before going idle. No mid-investigation messages, no follow-up messages, no "let me check X next" narration.
>
> **Bash commands that might prompt for permission:** prefer `Read`, `Glob`, `Grep` (with the `path` parameter) over shell tools like `awk`, `find | xargs grep`, or multi-file scans, because those trigger permission prompts that can deadlock your turn. Use Bash only for `git -C <worktree> diff|log|show`. If you find yourself about to run `awk`/`find -exec`/`xargs`, stop and use `Grep` instead.
>
> **Findings format:**
> - **Blocking** — real bugs in your focus area, unjustified convention breaks, missing acceptance criteria.
> - **Should-fix** — correctness concerns, missing tests, minor violations.
> - **Nits** — style, naming, small suggestions.
> - Each finding references `path/to/file.ext:LINE` and gives a concrete suggested change.
> - If you find nothing in your lane, SendMessage to team-lead with a single line: `No findings in {ROLE}.`
> - Be terse and specific. No em dashes, use hyphens, commas, colons, parentheses, or rewrite.

Role-specific focus strings:

- **Correctness:** "Logic bugs, race conditions, error handling, edge cases, security, data loss, API misuse. Ignore style, test coverage, and ticket scope, the other teammates own those."
- **Conventions:** "Repo conventions from CLAUDE.md, naming, file organization, patterns that diverge from the codebase, style consistency. Ignore logic bugs, test coverage, and ticket scope."
- **Tests:** "Test coverage and quality, missing cases, over-mocking, hand-crafted fixtures where generators exist, unit vs integration choice. Ignore production-code correctness beyond what the tests catch, and ignore conventions and scope."
- **Scope:** "Does the PR match the Jira ticket's acceptance criteria. Is there scope creep or drive-by changes that should be separate. Does the PR description match the actual changes. Ignore everything else."
- **Simplicity:** "Unnecessary abstractions, dead code, over-engineered solutions, things that could be three lines but are thirty, premature flexibility for hypothetical futures, wrappers around stdlib for no reason, half-finished implementations, error handling for cases that cannot happen. Ignore correctness bugs, test coverage, conventions, and scope. Quote the global rule when relevant: 'three lines of similar code beats a premature helper.' Be willing to call a finding even when the code is technically fine, simplicity is about whether it should exist at all."

### Step 5: Wait for all five teammates, then merge their findings (no synthesis yet)
Once all five teammates have returned their findings:

1. Merge findings across teammates. If two teammates flagged the same `file:line`, keep the more specific one and drop the duplicate.
2. Re-prioritize across the full set. A Blocking item from any teammate stays Blocking. Demote Should-fix items that duplicate a Blocking item in a different list.
3. Produce a draft consolidated list of Blocking / Should-fix / Nits, with each finding tagged by the originating role (e.g. `[Correctness]`, `[Simplicity]`). Hold this in memory, do NOT deliver it yet, you will pass it to the devil's-advocate next.

### Step 6: Spawn the devil's-advocate rebuttal pass
Spawn one more teammate, `devils-advocate`, with `subagent_type: "team-reviewer"`, sharing the same `{WORKTREE_PATH}`. This teammate runs after the five specialists because it argues against their findings, so the findings must exist first. This is a single-teammate spawn, not part of the parallel batch.

The devil's-advocate is read-only and does not have authority to override findings, it only proposes counterpoints that the lead weighs during synthesis.

> You are the **Devil's Advocate** on a review team. Five teammates (Correctness, Conventions, Tests, Scope, Simplicity) have already reviewed PR #{NUMBER} on branch `{BRANCH}` in repo `{OWNER}/{REPO}` on host `{HOST}`. Your job is to argue against their findings, not produce your own.
>
> **Read-only.** Same worktree rules as the other teammates. Do NOT mutate working-tree state. Do NOT run build commands. Use `git -C {WORKTREE_PATH} diff {BASE_BRANCH}...HEAD` for the diff. The lead owns the worktree lifecycle.
>
> **Worktree path:** `{WORKTREE_PATH}`. Detached HEAD at PR head SHA, no checkout needed. Use `git -C {WORKTREE_PATH} ...` and absolute paths inside the worktree, NEVER `cd {WORKTREE_PATH} && ...` (defeats the permission allowlist).
>
> **Your job:** Read every Blocking and Should-fix finding below. For each one, decide if it has a reasonable rebuttal. A good rebuttal is one of:
> - **False positive** - the finding is wrong on the merits. The code actually does the right thing, the convention does not apply, the test is sufficient, the line cited is misread. Be specific about why.
> - **Over-priority** - the finding is correct but should be a Nit or dropped, not Blocking or Should-fix. Justify why the severity is too high (e.g. impact is theoretical, code path is unreachable in practice, codebase has a documented exception).
> - **Out of scope for this PR** - the finding describes a real issue but it pre-exists the PR, or fixing it expands scope beyond what the ticket asked for. Cite where the pre-existing version lives.
> - **Conflicts with another finding or with CLAUDE.md** - two findings contradict each other, or one finding contradicts a documented project convention. Cite both sides.
>
> Do NOT rebut Nits unless they are factually wrong, Nits are cheap to ignore.
>
> Do NOT invent new findings. Do NOT critique the PR yourself. You are checking the reviewers, not the code.
>
> Be willing to return zero rebuttals. If the findings are all defensible, say so. Your value is in catching weak findings, not in always finding something to push back on.
>
> **Steps:**
> 1. Read `{WORKTREE_PATH}/CLAUDE.md` so you know the project's documented conventions.
> 2. Read each cited `file:line`. Do NOT trust the reviewer's quote, read it yourself.
> 3. For each finding you want to rebut, draft one paragraph: which finding (quote the file:line and the gist), what category of rebuttal (false positive / over-priority / out of scope / conflict), and the specific evidence (file:line, CLAUDE.md quote, or logical argument).
>
> **Output contract:** Deliver via `SendMessage` to `team-lead` exactly once. Format:
>
> ```
> ## Rebuttals
>
> ### Rebut: [Role] {file:line} - {one-line summary of original finding}
> Category: {false positive | over-priority | out of scope | conflict}
> Argument: {one to three sentences with concrete evidence}
>
> ### Rebut: ...
> ```
>
> If you have no rebuttals, send a single line: `No rebuttals, all findings stand.`
>
> No em dashes. Be terse. The lead decides what to keep, what to demote, what to drop.

Pass the draft findings list from Step 5 to the devil's-advocate verbatim as part of the prompt, under a heading "Findings to rebut".

### Step 7: Synthesize, applying rebuttals where you find them persuasive
You (the lead) are the judge. The devil's-advocate proposes, you decide.

1. For each rebuttal, decide: accept (drop or demote the finding), partially accept (rewrite the finding to be more accurate), or reject (the original finding stands).
2. Produce the final consolidated review:
   - One-paragraph overall assessment (ship, ship-with-fixes, or blocked). Mention which focus areas flagged Blocking items so the author knows where severity came from.
   - **Blocking** (merged, post-rebuttal).
   - **Should-fix** (merged, post-rebuttal).
   - **Nits** (merged).
   - Each finding references `path/to/file.ext:LINE` with a concrete suggested change.
   - If any teammate returned "No findings in {ROLE}", list those roles under a line like "Clean: {role1}, {role2}."
   - At the end, an optional **Rebuttals applied** section (one line per rebuttal you accepted): `[Role] {file:line}: dropped/demoted because {reason}`. Skip the section if you accepted no rebuttals.
   - No em dashes.

### Step 8: Clean up the worktree, shut down teammates, delete the team, then deliver
1. `git worktree remove {WORKTREE_PATH}`. If that fails because teammates left untracked files, run `git worktree remove --force {WORKTREE_PATH}`. Only force-remove the review worktree, never the user's main checkout.
2. `git worktree prune` to clear any stale entries.
3. Shut down every teammate. Idle teammates do not auto-clean, they sit in the team waiting for more messages until shut down. Send `SendMessage` with `message: {"type": "shutdown_request", "reason": "review complete"}` to each of: `correctness`, `conventions`, `tests`, `scope`, `simplicity`, and (if it ran) `devils-advocate`. You can fire these in a single batch of parallel tool calls. Do NOT wait for shutdown_response acknowledgements, the request itself terminates the teammate process.
4. Wait for the `teammate_terminated` system notifications to confirm every teammate is gone, then call `TeamDelete`. This removes `~/.claude/teams/{team-name}/` and `~/.claude/tasks/{team-name}/` so a re-run on the same PR does not collide with the old team file. `TeamDelete` fails if any teammate is still active, so confirm terminations first.
5. Deliver the consolidated review to the user as your final message. Do not summarize further. Do not re-run any teammate, even if their output was thin, unless the user asks.

### If a teammate hangs or fails to deliver
Do not silently fall back to `Agent` subagents - the user prefers to diagnose teammate issues in place. Report the failure with what you can observe (which teammate, what it last did, whether it went idle with or without a SendMessage to the lead) and wait for the user to direct next steps. The devil's-advocate is optional in the sense that if it hangs, you can synthesize without it - note that in the final message so the user knows the rebuttal pass was skipped.
