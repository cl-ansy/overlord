---
name: run-initiative
description: Build a whole initiative from one session - a parent GitHub issue whose phases are its sub-issues - with overlapping phases in parallel. Plans, builds and reviews each ready phase with background agents, and starts the next ones as PRs merge. Use when the user says "run the Roulette initiative", "work on initiative #148", "build the next phases", or wants a whole initiative worked at once. For a single issue or ticket use `work`.
---

Run the initiative: $ARGUMENTS

The argument is the parent issue, as `#<n>`, a link or its name, in the repo Claude was started in. With none, list the open ones (`gh issue list --label initiative --state open`) and ask which. If the issue has no sub-issues, say so and offer `work` instead.

One session runs the initiative until every phase has merged. Never ask the user to open another. Each phase is an issue with its own worktree, branch, saved plan and PR, built the way the `work` skill builds one. Read `../work/SKILL.md` first. Its "Issue references", "Saved plan", "Your steps" and "Steps" sections apply to each phase, except where this file differs. Section 4 is the other way to run one, with a single branch and PR for the whole initiative.

This session routes work and talks to the user. It doesn't read the codebase, write code or keep diffs. It holds each phase's state and decisions, and leaves the detail in files.

## 1. Read the initiative

- Read the parent's body and comments. Its Order section, if it has one, says which phases can overlap and why.
- List the phases: `gh api --paginate repos/<owner>/<repo>/issues/<n>/sub_issues --jq '.[] | {number, state, title}'`.
- For the parent and each open phase, list what blocks it: `gh api repos/<owner>/<repo>/issues/<n>/dependencies/blocked_by --jq '.[] | {number, state, title}'`.
- Look for work already under way: saved plans in `~/Code/overlord/state/work/tickets/`, matched by the issue link in `ticket.md`, then their branches, worktrees and PRs. Pick each up where it stopped. Nothing else records an initiative's state, so this is also how to resume after compaction or in a new session.

A phase is ready when it's open and everything blocking it is closed, the parent's blockers included. If the Order section names a dependency with no blocked-by link, or the two disagree, hold that phase and ask.

Print one line per phase with its number, topic and state (merged, in progress, ready, or blocked and by what), and say whether the initiative runs as a PR per phase or on one branch (section 4). Then start every ready phase, three at most, without asking which.

## 2. Run each phase

Phases run side by side. One that's waiting on the user, for a plan, a decision, a **You:** step or a pause between stretches, never holds up the others. Start every plan, question and report with the phase's title, such as `Roulette 2: Rules engine`.

1. **Set up.** Make the worktree and branch, with `--no-track`, and write `ticket.md`.
2. **Check.** An `Explore` agent does `work`'s step 2 in the worktree, read-only. Go on if the verdict is `Valid`. Otherwise show the user the evidence and wait.
3. **Plan.** An `architect` agent does steps 4 and 5 in the worktree, read-only, and returns the plan. Give it the paths of `ticket.md` and `notes.md` (below) and the check's result. Write what it returns to `plan.md` without the `Approved` line, and show the user the full plan.
4. **Approve.** Each phase's plan needs its own approval. Add the `Approved` line once it has one. A `plan.md` for a phase without that line is one the user hasn't answered, so show it again.
5. **Build and review.** Steps 6 to 9, with fresh `dev` and `reviewer` agents for each phase.
6. **Report.** Step 10. Open the PR only when the user asks, with `Closes #<phase>`.

When a plan names a file that another running phase's plan also names, say so with the plan. If both change the same part of it, recommend which goes first and hold the other until that one merges.

## 3. Move to the next phases

- When a phase is built, add what later phases need and can't get from the code, such as a decision the user made, to `~/Code/overlord/state/work/tickets/<repo>-initiative-<n>/notes.md`.
- A phase that needs another waits for its PR to merge. Never stack a branch on an unmerged one.
- Don't poll for merges, CI or deploys. When the user says a PR merged, confirm it with `gh pr view`, run `git fetch origin`, read the phases again and start what's now ready.
- If the merge changed files that a phase in progress also names, have that phase's `dev` agent merge the default branch into its own and run the affected tests.

When every phase is closed, say so. Closing the parent is the user's call.

## 4. One branch for the initiative

Run the initiative this way when the user asks for it ("one PR", "a single branch", "an initiative branch") or the repo's instructions do. Otherwise it's a PR per phase, as above. If nobody has asked and the Order section has each phase waiting on the one before, say with the first status that one branch would let them run with no merge in between, and carry on with a PR per phase until told otherwise.

Sections 1 to 3 hold except where these differ.

- **The branch.** `<kind>/<initiative topic>`, cut from the default branch with `--no-track` in a worktree of its own, where `<kind>` is the parent's kind label, or `feat` if it has none. This session owns it and merges into it. Record the mode, the branch and each merge in `notes.md`.
- **Phases.** Each phase's branch and worktree are cut from the initiative branch, not the default branch. The check, the plan, its approval, the build and the review are as in section 2. No phase gets a PR of its own.
- **Merging a phase in.** Once a phase's review fixes are committed and its checks pass, merge its branch into the initiative branch with `git merge --no-ff`, so each phase stays one range, and push. Phases merge in the order they finish review. If two were built side by side, have a `dev` agent run the project's checks in the initiative worktree after the second merge. If a merge conflicts, abort it, have that phase's `dev` agent merge the initiative branch into its own and rerun the tests, then merge again.
- **What's ready.** A phase that needs another starts building when that one is merged into the initiative branch, not the default branch. A phase branch is still never cut from another phase's branch. While the earlier phase builds, the later one's check and plan can run read-only in the earlier phase's worktree. Save a check that runs early as `check.md` beside `ticket.md`, since its plan may be written much later.
- **The default branch.** Run `git fetch origin` before cutting a phase. If the default branch has moved, merge it into the initiative branch first, with a `dev` agent in the initiative worktree to settle conflicts and run the checks.
- **The PR.** One PR from the initiative branch to the default branch, opened only when the user asks, as a draft once the first phase is merged in. Its body has a section per phase with the commit range, what changed, the decisions made and what wasn't run. It says `Closes #<phase>` only for phases already merged in, so add each line with its merge. Mark it ready after the last phase.
- **A phase that can't wait.** A phase with a **You:** step, one that CI/CD needs on the default branch before a later phase can build, or one the repo's instructions give a PR of its own, goes to the default branch in its own PR. Phases that need it wait for that merge, and the default branch is then merged into the initiative branch.

When the last phase is merged in and the PR is ready, say so. Merging it and closing the parent are the user's call.
