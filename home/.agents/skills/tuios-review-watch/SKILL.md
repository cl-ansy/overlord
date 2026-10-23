---
name: tuios-review-watch
description: Pointer for the PR review watch on tuios. The watch runs as a main session agent inside a tuios pane, not from this skill: start it with `claude --agent tuios-review-orchestrator` in a pane of the `reviews` session. Use when the user says "tuios review watch", "watch the channel in tuios", or asks how to start, stop or answer it.
---

PR review watch on tuios. Arguments: $ARGUMENTS

The watch is not started from a session with this skill. `tuios-review-orchestrator` is a main session agent that runs inside a tuios pane: it owns the 15 minute timer, starts every reviewer as a visible pane beside it, offers each draft in the tuios Inbox and in its own window, and posts only after the user answers.

Don't start, schedule or contact anything. Print this and stop:

```
tuios attach reviews               opens or creates the session (tuios new reviews if it says no such session)
claude --agent tuios-review-orchestrator
                                   in a pane there; type a channel name or anything to start
                                   (default channel: team-reviews)

Then:  ctrl+b d                    detach, everything keeps running
       ctrl+b i                    the Inbox: a draft is a question, digits answer it, enter opens the mail with the draft
       type into the watch pane    status, show, post, skip, rereview, tick, cleanup, stop, list
       ctrl+b n / ctrl+b p         move to a reviewer pane and back

One PR without the watch, from a claude pane in tuios:  /tuios-review org/repo#n
Drafts land in ~/.claude/review-watch/drafts/. State is ~/.claude/review-watch/<channel>.json, shared with
claude --agent review-orchestrator, so either resumes from the other's cursor.
```

The agent definition is `~/.claude/agents/tuios-review-orchestrator.md`; the reviewer prompt and the draft and posting rules are under `~/.agents/skills/tuios-review/references/`.
