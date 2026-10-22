---
name: review-watch
description: Watch a Slack channel for PR review requests and draft reviews for them. "/review-watch" (channel defaults to team-reviews) starts a long-lived pr-orchestrator agent and schedules its own ticks every 15 minutes; the orchestrator reads the channel, hands each new PR to a reviewer subagent via the GitHub MCP, cleans up review worktrees, recovers from GitHub auth and connection failures, and returns draft reviews for approval. "/review-watch stop" ends it. Use when the user says "watch the channel for PRs", "review-watch", or wants review requests picked up automatically. Nothing is posted without the user's go-ahead.
---

PR-review watch. Arguments: $ARGUMENTS

Parse the arguments as `[command] [channel]`. Commands: `start`, `tick`, `status`, `stop`, `list`; no command means `start`. The channel defaults to `team-reviews` when none is given, so a bare `/review-watch` starts the usual watch. A bare channel name means `start <channel>`. `list` (or `help`) prints the command reference and nothing else.

### list
Print exactly this and stop; don't start or contact the orchestrator:

```
/review-watch [channel]            start watching (default: team-reviews); ticks every 15 min
/review-watch status               next tick, orchestrator alive?, pending, reviewed, drafts awaiting you
/review-watch stop                 delete the schedule; orchestrator writes state and exits
/review-watch list                 this

Drafts land in the report and in ~/.claude/review-watch/drafts/. To post one, say which
("post the draft for org/repo#123", optionally "as request changes"); it's posted from this
session after your go-ahead, never by the orchestrator.
```

The work happens in a background `pr-orchestrator` agent that keeps its own context and state between ticks. This skill starts it, schedules the ticks, relays what it hands back, and posts approved drafts.

### start <channel>
1. If a `pr-orchestrator` agent named `pr-orchestrator` is already live (`ListAgents`), say so and stop; there is one watch per session.
2. Spawn it with the Agent tool: `subagent_type: "pr-orchestrator"`, `name: "pr-orchestrator"`, prompt:
   `Watch Slack channel "<channel>" for PR review requests posted from now on. The lead's email is <the user's email from context>. This message is the first tick.`
3. Schedule the ticks: `CronCreate` with `cron: "7,22,37,52 * * * *"`, `recurring: true`, `prompt: "/review-watch tick <channel>"`. Use the next-run time from the result when you tell the user.
4. Tell the user, in a few lines: the watch is running on `#<channel>`, when the first tick fires, that ticks only fire while the session is idle, that the schedule lives in this session (closing it stops the watch; the orchestrator's state file survives and `start` resumes from it), and that it re-arms itself if the 7-day cron expiry hits.

### tick <channel>
1. `ListAgents`. If `pr-orchestrator` is not live, respawn it exactly as in `start` step 2 (it resumes from its state file) instead of sending a message.
2. Otherwise `SendMessage` to `pr-orchestrator`: `tick`.
3. `CronList`. If no job with prompt `/review-watch tick <channel>` exists (the 7-day expiry deleted it), recreate it as in `start` step 3 and mention that in the report.
4. Say the tick is running in the background and stop. The orchestrator's report arrives as a message from the agent; relay it in full when it does. Do not predict or summarize results before they arrive.

### When the report arrives
- Print each draft as the orchestrator wrote it, then its summary lines (reviewed, skipped and why, updated since review, failed, worktrees swept).
- If it says a human is needed (GitHub auth, Slack access, a reviewer that failed twice), say exactly what it asked for. For `eiam_login`, offer to run `mcp__github__eiam_login` with environment `prod` from this session.
- Ask nothing else; the user will say which drafts to post.

### status
`CronList` for the tick job and its next run, `ListAgents` for the orchestrator, and `SendMessage` the orchestrator `status`; relay its answer (channel, cursor time, pending, reviewed count, drafts awaiting a decision).

### stop
1. `CronList`; `CronDelete` every job whose prompt starts with `/review-watch tick`.
2. `SendMessage` the orchestrator `stop`. It writes its state file and exits.
3. Confirm both to the user. State stays in `~/.claude/review-watch/<channel>.json`, so a later `start` resumes from the same cursor and nothing is re-reviewed.

### Posting (only on the user's explicit go-ahead)
Post from this session, not from the orchestrator, following `review-pr` Step 5: `pull_request_review_write` `create` with `commitID` = the draft header's head SHA and no `event` (pending review), `add_comment_to_pending_review` for each inline comment (`subjectType: "LINE"`, `side: "RIGHT"`), then `submit_pending` with the body and the approved event type. If any comment fails to attach, `delete_pending` and report the error. Confirm with `pull_request_read` `method: "get_reviews"` and report the review URL. Then `SendMessage` the orchestrator `posted org/repo#n` so it marks the draft as posted.
