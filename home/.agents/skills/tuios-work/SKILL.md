---
name: tuios-work
description: 'Pointer for working Jira tickets on tuios. The manager runs as a main session agent inside a tuios pane, not from this skill: start it with `claude --agent tuios-work-orchestrator` in a pane of the `work` session. Each ticket gets its own tuios session with a visible dev pane, review notes, Inbox decisions and tuios ship for the commit. Use when the user says "tuios work", "work on this ticket in tuios", or asks how to start, answer or stop it.'
---

Jira tickets on tuios. Arguments: $ARGUMENTS

The manager is not started from a session with this skill. `tuios-work-orchestrator` is a main session agent that runs inside a tuios pane: it validates, plans, builds, tests and reviews each ticket in a dev pane of its own session, asks for decisions in the tuios Inbox and in its own window, and commits with `tuios ship commit` only when told.

Don't start, schedule or contact anything. Print this and stop:

```
tuios attach work                  opens or creates the session (tuios new work if it says no such session)
claude --agent tuios-work-orchestrator
                                   in a pane there; type a ticket key to start it (add a repo name if
                                   this pane is not inside the repo), or a plan path such as
                                   docs/plans/phase-1a-frontend.md (absolute if the pane isn't in the repo)

Then:  ctrl+b d                    detach, everything keeps running
       ctrl+b i                    the Inbox: the manager's last line is its question; r on that row replies to it
       ctrl+b /                    jump to a ticket's session: its dev pane is tab 1, the reviewer tab 2
                                   (ticket sessions are filed under the work space in the sidebar)
       ctrl+b v  (in the dev pane) the ticket's diff; leave notes there and send them to the dev
       type into the work pane     status, show, approve, revise, feedback, commit, push, pr, drop, cleanup, stop, list
                                   one question at a time: a bare answer is for the ticket asked last; name another to skip ahead

Worktrees are ~/Code/dump/worktrees/<TICKET>, as with /work. State is ~/Code/overlord/state/work/state.json, shared
with claude --agent work-orchestrator. Inline, in this session, without any of that: /work TICKET.
```

The agent definition is `~/.claude/agents/tuios-work-orchestrator.md`.
