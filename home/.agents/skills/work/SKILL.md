---
name: work
description: Work on a Jira ticket, a GitHub issue (a link or #number) or an implementation plan (the path to a plan .md file in this repo, such as docs/plans/phase-1-frontend.md) - fetches details, checks the work still holds, sets up a worktree, then plans in this session, builds with dev agents and reviews the result with a fresh agent, with approval gates. For several at once with background build, test and review agents, run `claude --agent work-orchestrator` in a dedicated window instead. Use when the user says "work on TICKET-123", "pick up this ticket", "work on #57", "work on the phase 1 plan", or references a Jira issue, GitHub issue or plan file to implement.
---

Work on: $ARGUMENTS

A bare ticket key, a GitHub issue (see "Issue references" below) or a plan path (see "Plan references" below) runs the steps below, in this session. The commands `delegate`, `manage`, `status`, `approve`, `revise`, `feedback`, `drop` and `stop` belong to the orchestrator, which is no longer started from this skill. For any of them, and for `list` (or `help`, or no arguments), don't start, schedule or contact anything. Print this and stop:

```
/work TICKET                       work the ticket here, in this session
/work ISSUE                        work a GitHub issue the same way, as a link or #57
/work PLAN.md                      work the plan as one PR the same way, e.g. docs/plans/phase-1-frontend.md

claude --agent work-orchestrator   several tickets at once, with background build, test and review agents.
                                   Run it in a dedicated window and type a ticket key (and repo), an issue link or a plan path to start.
                                   Commands, typed bare in that window: approve, revise, feedback, drop, status, stop, list.
                                   State is in ~/Code/overlord/state/work/state.json; starting again resumes from it.
```

If a `work-orchestrator` agent from the old setup is still live in this session (`ListAgents`), say so and suggest `stop`.

## Plan references

Every work flow (this skill, `work-orchestrator` and `tuios-work-orchestrator`) takes the path to an implementation plan in place of a Jira key, such as `docs/plans/phase-1-frontend.md`. The work it names is a plan reference.

- **Path.** An argument ending in `.md` is a plan. The repo is the one Claude was started in (`git rev-parse --show-toplevel`), and a relative path is from its root. An absolute path names its own repo the same way. If the file doesn't exist, list the `.md` files under the repo's `docs/plans/` and ask which.
- **One PR.** A plan is one PR. Its commit sections (headings such as `### Commit 2: Vite, ...`) are built in order, and each becomes its own commit with its "Verify" line passing. A plan without commit sections is one commit.
- **PR sections.** A plan only splits into PR sections (`### PR 2: ...`) when CI/CD needs it. Such a plan is worked one PR section at a time, with any commit sections inside it as above. `/work` goes on to the next one in the same session, as step 10 says. Take the first PR section whose work hasn't landed on the default branch, and name it with the sections before it that you counted as landed, so a wrong pick shows up at the first report. The user can name a different PR number in reply.
- **Key.** The plan's file name without `.md`, plus `-pr-<n>` for a PR section: `phase-1-frontend`, or `<plan>-pr-2` for a split plan. The key stands in for the ticket key in the worktree (`~/Code/dump/worktrees/<KEY>`), tuios session, state and the per-ticket directory. If the key is already tracked for a different repo, prefix it with the repo's directory name.
- **Branch.** The key, except that a key starting with a change type (`feat-`, `fix-`, `refactor-`, `perf-`, `chore-` or `docs-`) takes the type as a folder: `feat-seat-camera` is branch `feat/seat-camera`, and `fix-deal-lag-pr-2` is `fix/deal-lag-pr-2`. A ticket's branch is its key.
- **Ticket text.** Read the plan from the repo's main checkout, not from the worktree, since a plan may not be committed yet. Write `ticket.md` with the plan path (and the PR section heading, for a split plan), the steps verbatim as the description, the "Verify" and "Done when" lines as the acceptance criteria, and the plan's goal, out-of-scope and decisions sections verbatim as context. If the file isn't on the default branch, say so: the worktree won't contain it.
- **Your steps.** A step that starts with **You:** is the user's: a console setting, a login, a manual deploy, anything on a cloud account. Never run it or work around it. When the build reaches one, commit what's done, then stop and print the step verbatim with the exact console path or `!` command, and wait for the user to say it's done before going on. A subagent or dev pane that reaches one ends its stage there and puts the step in its report; the orchestrator asks the user (`<KEY>: your step: <step>. done?`) and sends the build on from that step when they answer.
- **Still holds.** Step 2 applies as written. Also check that what the plan builds on has landed, such as an earlier phase or, for a split plan, the earlier PR sections, and name any that haven't. Work whose prerequisites haven't landed is `Can't tell`, not `Valid`.
- **Planning.** The plan already exists, so don't write a new one. Check it against the code and write the plan as its commit sections and steps with corrections: what changed since it was written, steps that are missing or wrong, and open questions. Approval works as for a ticket.
- **No Jira.** There is no ticket to fetch, link or comment on. Don't edit the plan file unless the section says to, such as checking off its roadmap box.

## Issue references

Every work flow also takes a GitHub issue in place of a Jira key: a link such as `https://github.com/<owner>/<repo>/issues/57`, or `#57` for the repo Claude was started in. The work it names is an issue reference.

- **Repo.** The link's repo has to be the one Claude was started in (`git remote get-url origin`). If it isn't, say so and stop.
- **gh.** Use the `gh` CLI. It's excluded from the sandbox only when the whole command is `gh`, so run it with no `cd`, pipe or redirect, and shape output with `--json` and `--jq`.
- **Fetch.** `gh issue view <n> --repo <owner>/<repo> --json number,title,body,labels,state,comments`, and the issues it's blocked by with `gh api repos/<owner>/<repo>/issues/<n>/dependencies/blocked_by --jq '.[] | {number, state, title}'`.
- **Plan.** If the body or a comment names a plan file in the repo, work that plan as a plan reference, and use the issue only for the PR's `Closes #<n>`.
- **Key.** The issue's kind label (`feat`, `fix`, `refactor`, `perf`, `chore` or `docs`), then a topic of two to four words from the title in lowercase kebab case: `#52 Bet panel layout shift and arrow buttons`, labelled `fix`, is `fix-bet-panel-layout`. If it has no kind label, or more than one, ask which. The key names the worktree, tuios session, state and per-ticket directory, and its branch takes the kind as a folder, as "Plan references" says (`fix/bet-panel-layout`). Print the key in the step 1 summary so a bad pick shows up before the worktree exists.
- **Ticket text.** Write `ticket.md` with the issue link, its title, its labels, the body verbatim as the description, and the comments verbatim as context.
- **Still holds.** Step 2 applies as written. Also check that the issue is open and that every issue it's blocked by is closed. Name any open blocker: work blocked by one is `Can't tell`, not `Valid`.
- **No Jira.** Don't comment on, label, assign or close the issue. When the user asks for a PR, its body says `Closes #<n>`.

## Saved plan

One `/work` run plans, and builds through `dev` agents. Never ask the user to start another session or run `/work` again to build an approved plan. A plan split into stretches, as step 6 says, or into PRs is also saved, so the build survives compaction or a session that dies. It goes in the per-ticket directory the orchestrators use, `~/Code/overlord/state/work/tickets/<KEY>/` (`mkdir -p` it first).

- **Writing.** When the user approves such a plan in step 5, write `ticket.md` there (the ticket text, as the reference sections say, or the Jira summary, description and acceptance criteria) and `plan.md`. `plan.md` starts with the line `Approved <date> in /work, worktree <path>`, then holds the approved plan in full: its stretches in order, each with its steps, files and verify line, then the decisions the user made. Then go on to step 6 in this session.
- **Reading.** At the start of step 1, look for `<KEY>/plan.md`. For an issue, look first for the directory whose `ticket.md` has the issue's link, and use its name as the key. A `plan.md` with the `Approved` line is the plan: say you found it, run `git fetch origin`, and go to step 6 in the worktree it names, without steps 2 to 5, from the first PR that hasn't merged and its first stretch whose commits aren't on the branch. If the default branch has changed a file the plan names since that date, say which before building. A `plan.md` without the line is an orchestrator's, so say so and ask.
- **No comments.** These files are local. The "No Jira" items above stand.

## Steps

Follow these steps in order:

**Sandbox.** The repo's `.git/worktrees` is read-only in the Bash sandbox, so
run these with `dangerouslyDisableSandbox: true` from the first try, each as a
command of its own. Everything else stays sandboxed.

- `git worktree add`
- `git add` and `git commit` in a worktree, whose index is in that folder

### 1. Fetch Jira Ticket Details
- Look for a plan an earlier session saved first, as "Saved plan" says
- For a plan path, pick the section and read it as "Plan references" says instead, and use its key as `{TICKET_ID}` below. For a GitHub issue, fetch it as "Issue references" says and use its key. The rest of this step is for Jira keys.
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
- `{BRANCH}` is the ticket ID, or for a plan or an issue the branch "Plan references" gives.
- If the current branch already matches `{BRANCH}` (contains it), skip worktree creation and work directly in the current directory. Tell the user you're working in-place on the existing branch.
- Otherwise, create a worktree so the user's current branch is never affected:
  - Check if a branch already exists for this ticket: `git branch -a --list "*{BRANCH}*"`
  - Create the worktree under `~/Code/dump/worktrees/`, in a directory named after the ticket (`mkdir -p` it first):
    - If a branch exists: `git worktree add ~/Code/dump/worktrees/{TICKET_ID} {BRANCH_NAME}`
    - If no branch exists: `git worktree add -b {BRANCH} ~/Code/dump/worktrees/{TICKET_ID} $(git symbolic-ref refs/remotes/origin/HEAD --short)`
  - Tell the user where the worktree was created

### 4. Examine the Codebase
- Start from lists and searches in the worktree: `git ls-files <dir>`, Glob, and Grep for the names the ticket uses
- Open a file only when a plan decision depends on what's in it, and read the part the search pointed at, not the whole file
- For a question that spans many files, send an Explore agent and keep its answer
- Note which tests, scripts and generated files exist. Don't read them to plan
- Look at a mockup or design as a screenshot, never as HTML source. Grep the source only for an exact value the plan needs

### 5. Create Implementation Plan
- For a plan reference, start from the plan section and correct it against the code, as "Plan references" says, instead of writing a plan from scratch
- Break the ticket into concrete implementation steps
- Each step should reference specific files and what changes are needed
- Present the plan to the user and **wait for approval** before proceeding
- Say in the plan whether it's split into stretches, as step 6 says, and which steps each one holds
- Once a plan split into stretches or PRs is approved, save it as "Saved plan" says and keep going

### 6. Implement
- Never build in the session that planned, however small the change. It plans, starts `dev` agents and keeps their reports. A fix after a build goes to that stretch's agent with SendMessage, or to a fresh one if it's gone
- Each PR is one stretch, built by a fresh `dev` agent, however many commits it has. A PR that spans areas which don't share files is split into stretches, one per area, each built by a fresh `dev` agent in turn. Never split a stretch by commit. The agent does steps 7 and 8 too, so its prompt says so. The prompt has the worktree path, that stretch's steps and files, its verify line, and the earlier decisions it depends on, never the whole plan or ticket. Keep its report, not its diff
- If working in a worktree, all file reads, edits, writes, and shell commands MUST use the worktree path, not the original repo path
- Follow the project conventions in its AGENTS.md or CLAUDE.md
- Make incremental progress - don't try to change everything at once
- Pause after each stretch to let the user review and discuss before starting the next

### 7. Lint & Test
- Run the project's lint and typecheck commands (from its AGENTS.md, CLAUDE.md, or package scripts) and fix violations without suppressing rules
- Run the existing related tests with the project's test command
- Write new tests for any new behavior introduced
- Run the full unit test suite one final time to confirm no regressions

### 8. Commit
- Commit in the worktree without asking. For a plan, make one commit per commit section, in order, as each section's "Verify" line passes, not all at the end. For a ticket, one commit, or a few if the work splits cleanly
- Subject line: imperative mood, 50 chars or less, summarize the change
- Body: explain WHY the change was made, not what - the diff shows what

### 9. Review
- Once a PR's last stretch is committed, and before the summary, start one fresh `reviewer` agent. This session briefs it, never the `dev` agent
- Give it the worktree path, the ticket text, the approved plan and the range `<default branch>...HEAD`. Leave out the dev's report and your own view of the code, so it judges the diff cold. There's no PR to fetch
- It checks the diff against the ticket and the repo's AGENTS.md files, the changed folders' own included. Each finding has `file:line`, the failure scenario, the fix, and whether it was verified
- Send Critical findings and Requirements Gaps to the stretch's `dev` agent in one batch. It checks each against the code first, says why if one is wrong, adds a test for each fix, reruns lint, typecheck and the tests, and commits the fixes as new commits
- If the repo defines a `designer` agent and the PR changes how something looks, start it alongside the reviewer. Give it the full paths of screenshots of the final UI, at desktop and phone sizes and with real content, and one line on what each screen is for. Ask the `dev` agent for the screenshots first. It hasn't seen the code, so judge what each finding costs before acting on it. Send the `dev` agent only a `Problem` that a small edit to what's already there fixes, such as copy, a size, a gap, a color token or a sort order. Look for that smaller fix first when the one it suggests is bigger. Never accept one that adds a component, state, a request, an API field, a setting or a dependency, that changes something other screens share, or that goes against a decision the user made. Those, and what it marks `Taste`, go to the user in the summary, each with its cost and the smaller fix if there is one. The summary also says whether a design review ran
- One round only. Don't review the fixes again

### 10. Summary
- Print a summary of all changes made (files modified/created, tests added) and the commits (`git log --oneline <default branch>..HEAD`)
- Say what the review found, what was fixed, and what's left: unresolved findings, Suggestions worth the user's time, and findings the dev rejected with the reason
- If working in a worktree, remind the user of the worktree location so they can navigate to it
- Pushing the branch from its worktree is fine without asking. When working in-place in the repo's main worktree, ask first
- Do NOT open a PR - wait for the user to explicitly ask
- If working in a worktree, do NOT remove it - the user will manage its lifecycle
- If the plan has another PR, name it and wait in this session for the user to say this one has merged and any **You:** step is done. Then run `git fetch origin`, make a new worktree and branch from the default branch, and build the next PR from step 6. Ask for approval again only if what landed changes the plan
