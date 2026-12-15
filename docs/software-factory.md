# The tuios setup as a software factory

A "software factory" is a pipeline where agents take work from spec to shipped code. The reference design is StrongDM's ([Simon Willison's write-up](https://simonwillison.net/2026/Feb/7/software-factory)): specs plus acceptance scenarios kept outside the codebase where the building agents can't see them, clones of third-party services to run those scenarios against, many non-interactive agents working in parallel, and a pass-rate score as the only gate. Humans write specs, curate scenarios and watch the score. They don't write or read the code.

Addy Osmani splits these into [light and dark factories](https://addyosmani.com/blog/software-factories/). A dark factory has no human in the loop between spec and ship. A light factory is the same machine with human gates, usually at spec approval and merge.

`tuios-work-orchestrator` is a light factory. Per ticket: validate (does the ticket still hold?), plan, **you approve the plan**, build, test, review in a fresh pane, fix (at most two rounds), then **you approve the commit**. Every worker is a visible tuios pane you can read and type into, finished panes wake the manager through `tuios queue` instead of a timer, and nothing is pushed unless you ask.

| | Dark factory | Light factory | tuios setup |
|---|---|---|---|
| Input | Spec + hidden scenarios | Spec | Jira ticket, re-validated before work starts |
| Human gates | None | Spec, merge | Plan approval, commit |
| Workers | Many, unattended | Many, unattended | One visible, interactive dev pane per ticket |
| Verification | Scenario pass rate | Tests + human merge review | Repo tests + a fresh-context reviewer pane |
| Failure handling | Iterate until the score clears | Varies | Two fix rounds, then hand back with findings |
| Shipping | Automatic | Automatic after merge | Never pushes or opens a PR unasked |

**Pros**
- Comprehension debt stays near zero: you approve every plan and every commit, so no code lands that you haven't seen.
- The plan gate catches a misread ticket before any code exists, which is the cheapest place to catch it.
- Guards most factories skip: the validate stage catches stale tickets, the fresh reviewer pane stops the author grading its own work, and the capped fix loop stops endless iteration.
- Turn checkpoints in the dev pane make any stage undoable.

**Cons**
- Your attention is the throughput limit. Two gates per ticket means the factory moves as fast as you can read plans and diffs, and it spends your context doing it.
- Verification is the soft spot. Tests live in the worktree the dev pane edits, and the reviewer is the same model family as the builder, so both can share the builder's blind spots. There's no check the builder can't see.
- There's no measurement. Nothing tracks whether the factory is getting better or worse: no pass rates, no count of what slipped through to human PR review.

The way to go darker is better verification, not more agents: checks the builder can't see, and a record of how often they catch things. Until those exist, the two gates are what keep this from accumulating code nobody understands.
