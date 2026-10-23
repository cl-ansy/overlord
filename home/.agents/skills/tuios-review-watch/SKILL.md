---
name: tuios-review-watch
description: Start the PR review watch on tuios. Opens a `reviews` session with an orchestrator pane (a claude agent running the watch prompt) and a ticker pane; reviewers run as visible panes you can type into, drafts are offered through the tuios Inbox, and nothing is posted without an Inbox answer. Use when the user says "tuios review watch", "watch the channel in tuios", or wants the pane-based version of /review-watch. status and stop are here too. Needs tuios 0.10+ with the claude-code integration installed.
---

PR review watch on tuios. Arguments: $ARGUMENTS

Parse as `[command] [channel]`. Commands: `start` (default), `status`, `stop`, `list`. The channel defaults to `team-reviews`. After `start`, the watch lives in tuios, not here: the person talks to the orchestrator by typing into its pane and answers drafts in the Inbox. This session only starts, inspects or stops it.

The orchestrator prompt is `~/.agents/skills/tuios-review-watch/references/orchestrator.md`; the ticker is `~/.agents/skills/tuios-review-watch/scripts/tick.sh`. Both read like a spec: fix them there, not here.

`tuios` from this session needs the daemon socket allowed in the sandbox (`sandbox.network.allowUnixSockets` in `~/.claude/settings.json`). If `tuios ls` says `Permission denied connecting to the TUIOS daemon socket`, stop and say so.

### list
Print exactly this and stop:

```
/tuios-review-watch [channel]      start the watch in tuios session "reviews" (default: team-reviews)
/tuios-review-watch status         panes, their state, what is waiting in the Inbox
/tuios-review-watch stop           close the ticker and the orchestrator pane; reviewers keep running

In tuios:  tuios attach reviews    see it; prefix i opens the Inbox, digits answer a question
  type into the "watch" pane:      tick, status, show org/repo#n, post org/repo#n, skip, rereview, stop, list
Drafts land in ~/.claude/review-watch/drafts/. State is ~/.claude/review-watch/<channel>.json,
shared with the Claude-native watch (claude --agent review-orchestrator), so either resumes from it.
```

### start [channel]
1. `tuios list-agents -s reviews --json`. A window named `watch` already there means the watch is running: say so, print `status`, stop.
2. `mkdir -p ~/.claude/review-watch/drafts ~/Code/dump/worktrees`.
3. Start the orchestrator pane. The prompt is short on purpose; the pane reads the long one itself:
   ```sh
   tuios start-agent claude --name watch -s reviews --cwd ~/.claude/review-watch --ready-timeout 120000 \
     --prompt 'Read ~/.agents/skills/tuios-review-watch/references/orchestrator.md and follow it. Channel: <channel>. Person: <the user email from context>. GitHub login: <the user GitHub login, my-login unless told otherwise>.'
   ```
   `start-agent` returns once the prompt is taken. A non-zero exit saying the pane "is not ready" is a first-run question in that pane (trust the folder, a login); tell the user to answer it in the pane and run `start` again.
4. Start the ticker beside it:
   ```sh
   tuios new-window -s reviews ticker --no-focus -- ~/.agents/skills/tuios-review-watch/scripts/tick.sh watch 900
   ```
5. Tell the user, in a few lines: the watch is running in tuios session `reviews`; `tuios attach reviews` from a terminal shows it; the first tick is running now and the ticker sends one every 15 minutes; drafts arrive as Inbox questions (prefix `i`, digits answer) with the draft text mailed alongside; typing into the `watch` pane works for `tick`, `status`, `post`, `skip`, `rereview`, `stop`, `list`.

### status
`tuios list-agents -s reviews` and `tuios list-attention -s reviews`; print both, then say in a line how many reviewers are running, whether the `watch` pane is idle or working, and what the Inbox is waiting on. Do not type into the `watch` pane from here; if the user wants the orchestrator's own status, they type `status` in it.

### stop
1. `tuios close-window -s reviews ticker`.
2. `tuios ask-agent -s reviews -w watch --timeout 60000 'stop'` so state is written, then `tuios close-window -s reviews watch`. If `ask-agent` refuses with `agent_blocked`, the pane is on a prompt: say so and leave it for the user.
3. Say what is still running (`tuios list-agents -s reviews`): reviewer panes are left alone, and a later `start` collects their drafts from the state file.
