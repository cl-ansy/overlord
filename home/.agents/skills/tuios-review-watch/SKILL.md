---
name: tuios-review-watch
description: 'Pointer for the PR review manager on tuios. It runs as a main session agent inside a tuios pane, not from this skill: start it with `claude --agent tuios-review-orchestrator status` in a pane of the `review` session, then hand it PRs to review. Use when the user says "tuios review watch", "review these PRs in tuios", or asks how to start, stop or answer it.'
---

PR review manager on tuios. Arguments: $ARGUMENTS

The manager is not started from a session with this skill. `tuios-review-orchestrator` is a main session agent that runs inside a tuios pane. You give it PRs; it starts every reviewer as a visible pane beside it, and posts only after you answer. Each reviewer mails its finished draft to your Inbox; the manager runs when you type, and does nothing between your messages. It has no timer and does not read Slack.

Don't start, schedule or contact anything. Print this and stop:

```
tuios attach review                opens or creates the session (tuios new review if it says no such session)
claude --agent tuios-review-orchestrator status
                                   in a pane there (status runs its first turn); then type PR URLs or org/repo#n

Then:  ctrl+b d                    detach, everything keeps running
       ctrl+b i                    the Inbox: a finished draft is a row, r replies with your decision
       type into the manager pane  PRs, status, show, post, skip, rereview, tick, cleanup, list
       ctrl+b /                    jump to a review's session (reviews are filed under the review space in the sidebar)

One PR without the manager, from a claude pane in tuios:  /tuios-review org/repo#n
Drafts land in ~/Code/overlord/state/review/drafts/. State is ~/Code/overlord/state/review/tuios.json.
```

The agent definition is `~/.claude/agents/tuios-review-orchestrator.md`; the reviewer prompt and the draft and posting rules are under `~/.agents/skills/tuios-review/references/`.
