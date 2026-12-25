---
name: run-initiative
description: Build a whole initiative from one session - a parent GitHub issue whose phases are its sub-issues - on one initiative branch, with overlapping phases in parallel. Plans, builds and reviews each ready phase with background agents, merges each reviewed phase into the initiative branch without asking, decides deviations itself and records them, and opens one PR for the whole initiative at the end. Use when the user says "run the Roulette initiative", "work on initiative #148", "build the next phases", or wants a whole initiative worked at once. For a single issue or ticket use `work`.
---

Run the initiative: $ARGUMENTS

The argument is the parent issue, as `#<n>`, a link or its name, in the repo Claude was started in. With none, list the open ones (`gh issue list --label initiative --state open`) and ask which. If the issue has no sub-issues, say so and offer `work` instead.

One session runs the initiative from the first phase to its PR. Never ask the user to open another. The initiative has one branch and one worktree, which this session owns for the whole run. Each phase is an issue with its own worktree, branch and saved plan, built the way the `work` skill builds one, then merged into the initiative branch. No phase gets a PR. Read `../work/SKILL.md` first. Its "Issue references", "Saved plan", "Your steps" and "Steps" sections apply to each phase, except where this file differs.

This session routes work, merges phases and talks to the user. It doesn't read the codebase, write code or keep diffs. It holds each phase's state and decisions, and leaves the detail in files.

After a plan is approved, the phase runs to its merge with no further question. This session doesn't ask before merging a phase, pushing the initiative branch or opening the PR, and it doesn't pause between a plan's stretches. It stops for the user only where section 5 says.

The initiative's files live in `~/Code/overlord/state/work/tickets/<repo>-initiative-<n>/` (`mkdir -p` it first).

- `notes.md` has the initiative branch, its worktree, each merge with its commit range, and what later phases need and can't get from the code.
- `deviations.md` is the record section 5 describes.

## 1. Read the initiative

- Read the parent's body and comments. Its Order section, if it has one, says which phases can overlap and why.
- List the phases: `gh api --paginate repos/<owner>/<repo>/issues/<n>/sub_issues --jq '.[] | {number, state, title}'`.
- For the parent and each open phase, list what blocks it: `gh api repos/<owner>/<repo>/issues/<n>/dependencies/blocked_by --jq '.[] | {number, state, title}'`.
- Look for work already under way. Read `notes.md` and `deviations.md` if they exist, then the saved plans in `~/Code/overlord/state/work/tickets/`, matched by the issue link in `ticket.md`, then their branches and worktrees. Pick each phase up where it stopped. Nothing else records an initiative's state, so this is also how to resume after compaction or in a new session.

A phase is merged when `notes.md` records its merge into the initiative branch. A phase is ready when it's open, every phase blocking it is merged, and every blocker outside the initiative is closed. If the Order section names a dependency with no blocked-by link, or the two disagree, treat the phase as dependent and record it as a deviation.

Print one line per phase with its number, topic and state (merged, in progress, ready, or blocked and by what). Then set up the initiative branch and start every ready phase, three at most, without asking which.

## 2. The initiative branch

- **Branch and worktree.** The branch is `<kind>/<initiative topic>`, where `<kind>` is the parent's kind label, or `feat` if it has none. Cut it from the default branch with `--no-track`, after `git fetch origin`, in the worktree `~/Code/dump/worktrees/<repo>-initiative-<n>`. Write both to `notes.md` and push the branch. If `notes.md` already names them, use those.
- **Whose it is.** Only this session merges into the initiative branch. `dev` agents commit to phase branches. A `dev` agent works in the initiative worktree only when this file sends one there, to settle a merge or run the checks.
- **The default branch.** Run `git fetch origin` before cutting a phase. If the default branch has moved, merge it into the initiative branch first, with a `dev` agent in the initiative worktree to settle conflicts and run the project's checks. Never rebase the initiative branch.

## 3. Run each phase

Phases run side by side. One that's waiting on the user, for a plan or a **You:** step, never holds up the others. Start every plan, question and report with the phase's title, such as `Roulette 2: Rules engine`.

1. **Set up.** Cut the phase's branch from the initiative branch, never from the default branch or another phase's branch, in its own worktree with `--no-track`. Write `ticket.md`.
2. **Check.** An `Explore` agent does `work`'s step 2 in the worktree, read-only. Go on if the verdict is `Valid`. Any other verdict is a deviation, decided as section 5 says.
3. **Plan.** An `architect` agent does steps 4 and 5 in the worktree, read-only, and returns the plan. Give it the paths of `ticket.md`, `notes.md` and `deviations.md`, and the check's result. Write what it returns to `plan.md` without the `Approved` line, and show the user the full plan.
4. **Approve.** Each phase's plan needs its own approval. Add the `Approved` line once it has one. A `plan.md` for a phase without that line is one the user hasn't answered, so show it again.
5. **Build and review.** Steps 6 to 9, with fresh `dev` and `reviewer` agents for each phase, and no pause between stretches. The reviewer's range is `<initiative branch>...HEAD`.
6. **Merge.** Section 4, as soon as the review's fixes are committed and the checks pass.

A phase that needs another starts building when that one is merged into the initiative branch. While the earlier phase builds, the later one's check and plan can run read-only in the earlier phase's worktree. Save a check that runs early as `check.md` beside `ticket.md`, since its plan may be written much later.

When a plan names a file that another running phase's plan also names, say so with the plan. If both change the same part of it, pick which goes first, hold the other until that one is merged, and record the choice as a deviation.

## 4. Merge a phase in

Merge without asking. The user approved the plan, and the review stands in for their look at the diff.

- **When.** The phase's review ran, its Critical findings and Requirements Gaps are fixed or rejected with a recorded reason, and lint, typecheck and the tests pass in the phase's worktree.
- **How.** In the initiative worktree, run `git merge --no-ff <phase branch>`, so each phase stays one range, then push. Phases merge in the order they finish review. `git merge` writes the worktree's index, so run it with `dangerouslyDisableSandbox: true`, as `work`'s "Sandbox" note says for commits.
- **Conflicts.** If a merge conflicts, abort it. Have that phase's `dev` agent merge the initiative branch into its own branch and rerun the tests, then merge again.
- **Side by side.** If two phases were built at the same time, have a `dev` agent run the project's checks in the initiative worktree after the second merge. A failure there is fixed on the initiative branch by that agent, as new commits, and recorded as a deviation.
- **After.** Add the merge and its commit range to `notes.md`, with what later phases need to know. Print a short report for the phase: what changed, what the review found, what was fixed, and any deviation. Then read the phases again and start what's now ready. Leave the phase's worktree and branch in place.

## 5. Deviations

A deviation is anything that departs from an issue, an approved plan or the initiative's order. Examples are a check that comes back `Partly valid` or `Already fixed`, a plan step that turns out wrong during the build, work the plan missed, a review finding the `dev` agent rejects, a dependency the issues don't agree on, and a check that fails for a reason outside the phase.

Decide each one in this session and keep going. Pick the option closest to what the issue and the approved plan were after, and prefer the smaller change. When a `dev` agent reports one, answer it with SendMessage so the build carries on.

Write each to `deviations.md` when it's decided, not at the end.

```
## <date> <phase title>
Expected: what the issue, plan or order said
Did: what was done instead
Why: the evidence, and the options turned down
Affects: later phases, files or decisions it touches
Undo: the commit or step that reverses it
```

Mention each one in the phase's report after its merge. A later phase's `architect` and `dev` agents get the path of `deviations.md`.

Stop a phase and ask the user only for these. The other phases carry on.

- A step that starts with **You:**, or anything else on a cloud account. Commit what's done and print the step, as `work` says.
- A phase that later phases can't build on until CI/CD has it on the default branch. Say which phase and why, and recommend whether to give it a PR of its own.
- A decision with no defensible option from the issue, the plan or the code, where a wrong guess would mean rebuilding the phase. Give the options and a recommendation.
- Anything that would act outside the initiative's branches and worktrees.

A design finding marked `Taste`, or one whose fix `work`'s step 9 keeps for the user, doesn't hold the merge. Record it in `deviations.md` as open, with its cost.

A phase that's `Already fixed` gets no branch. Record it and count it as merged for the phases that need it.

## 6. The PR

Open one PR for the whole initiative when every phase is merged, without waiting to be asked. Running this skill is the ask.

- **Before.** Run `git fetch origin`. If the default branch has moved, merge it into the initiative branch. Have a `dev` agent run the project's lint, typecheck and full tests in the initiative worktree, then push.
- **Body.** Write it to a file and pass it with `--body-file`. It has the motivation, then a section per phase with its commit range, what changed, and what wasn't run. After those comes a Deviations section with every entry from `deviations.md`, the open ones first. It ends with `Closes #<phase>` for each phase merged in. It never closes the parent, or a phase recorded as `Already fixed`.
- **Open.** `gh pr create --base <default branch> --head <initiative branch>`, ready for review, not a draft.

If a phase is still waiting on the user when the rest are merged, don't open the PR. Say which phase and what it needs.

When the PR is open, print its link, the deviations and anything left for the user. Merging it and closing the parent are the user's call.
