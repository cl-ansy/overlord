---
name: run-initiative
description: Build a whole initiative from one session - a parent GitHub issue whose phases are its sub-issues - with overlapping phases in parallel. Plans, builds and reviews each ready phase with background agents, and starts the next ones as PRs merge. Use when the user says "run the Roulette initiative", "work on initiative #148", "build the next phases", or wants a whole initiative worked at once. For a single issue or ticket use `work`.
---

Run the initiative: $ARGUMENTS

The argument is the parent issue, as `#<n>`, a link or its name, in the repo Claude was started in. With none, list the open ones (`gh issue list --label initiative --state open`) and ask which. If the issue has no sub-issues, say so and offer `work` instead.

One session runs the initiative until every phase has merged. Never ask the user to open another. Each phase is an issue with its own worktree, branch, saved plan and PR, built the way the `work` skill builds one. Read `../work/SKILL.md` first. Its "Issue references", "Saved plan", "Your steps" and "Steps" sections apply to each phase, except where this file differs.

This session routes work and talks to the user. It doesn't read the codebase, write code or keep diffs. It holds each phase's state and decisions, and leaves the detail in files.

## 1. Read the initiative

- Read the parent's body and comments. Its Order section, if it has one, says which phases can overlap and why.
- List the phases: `gh api --paginate repos/<owner>/<repo>/issues/<n>/sub_issues --jq '.[] | {number, state, title}'`.
- For the parent and each open phase, list what blocks it: `gh api repos/<owner>/<repo>/issues/<n>/dependencies/blocked_by --jq '.[] | {number, state, title}'`.
- Look for work already under way: saved plans in `~/Code/overlord/state/work/tickets/`, matched by the issue link in `ticket.md`, then their branches, worktrees and PRs. Pick each up where it stopped. Nothing else records an initiative's state, so this is also how to resume after compaction or in a new session.

A phase is ready when it's open and everything blocking it is closed, the parent's blockers included. If the Order section names a dependency with no blocked-by link, or the two disagree, hold that phase and ask.

Print one line per phase with its number, topic and state (merged, in progress, ready, or blocked and by what). Then start every ready phase, three at most, without asking which.

## 2. Run each phase

Phases run side by side. One that's waiting on the user, for a plan, a decision, a **You:** step or a pause between stretches, never holds up the others. Start every plan, question and report with the phase's title, such as `Roulette 2: Rules engine`.

1. **Set up.** Make the worktree and branch, with `--no-track`, and write `ticket.md`.
2. **Check.** An `Explore` agent does `work`'s step 2 in the worktree, read-only. Go on if the verdict is `Valid`. Otherwise show the user the evidence and wait.
3. **Plan.** An `architect` agent does steps 4 and 5 in the worktree, read-only, and returns the plan. Give it the paths of `ticket.md` and `notes.md` (below) and the check's result. Write what it returns to `plan.md` without the `Approved` line, and show the user the full plan.
4. **Approve.** Each phase's plan needs its own approval. Add the `Approved` line once it has one. A `plan.md` for a phase without that line is one the user hasn't answered, so show it again.
5. **Build and review.** Steps 6 to 9, with fresh `dev`, `reviewer` and `qa` agents for each phase.
6. **Report.** Step 10. Open the PR only when the user asks, with `Closes #<phase>`.

When a plan names a file that another running phase's plan also names, say so with the plan. If both change the same part of it, recommend which goes first and hold the other until that one merges.

## 3. Move to the next phases

- When a phase is built, add what later phases need and can't get from the code, such as a decision the user made, to `~/Code/overlord/state/work/tickets/<repo>-initiative-<n>/notes.md`.
- A phase that needs another waits for its PR to merge. Never stack a branch on an unmerged one.
- Don't poll for merges, CI or deploys. When the user says a PR merged, confirm it with `gh pr view`, run `git fetch origin`, read the phases again and start what's now ready.
- If the merge changed files that a phase in progress also names, have that phase's `dev` agent merge the default branch into its own and run the affected tests.

When every phase is closed, say so. Closing the parent is the user's call.
