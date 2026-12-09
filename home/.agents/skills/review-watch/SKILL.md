---
name: review-watch
description: 'Pointer for the PR review watch. The watch runs as the main session agent, not from this skill: start it with `claude --agent review-orchestrator` in a dedicated window. Use when the user says "review-watch", "watch the channel for PRs", or asks how to start, stop or interact with it.'
---

PR-review watch. Arguments: $ARGUMENTS

The watch is no longer started from a session with this skill. `review-orchestrator` is the main session agent: it owns the 15 minute timer, talks to the user directly, and posts a draft only after the user okays it in that window.

Don't start, schedule or contact anything. Print this and stop:

```
claude --agent review-orchestrator run in a dedicated window; type a channel name or anything to start
                                   (default channel: the work context's review channel)

Commands, typed bare in that window: status, show, post, skip, rereview, tick, stop, list.
Drafts land in ~/Code/overlord/state/review/drafts/. State is in ~/Code/overlord/state/review/<channel>.json,
so starting again resumes from the same cursor.
```

If a `pr-orchestrator` agent from the old setup (its previous name) is still live in this session (`ListAgents`), say so and suggest `stop` in the window that started it.

The agent definition is `~/.claude/agents/review-orchestrator.md`.
