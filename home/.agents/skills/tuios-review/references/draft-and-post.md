# Draft reviews: format, voice, posting

Shared by `tuios-review`, `tuios-review-watch`, and the Claude-native `review` skill (its Step 5 is the origin of the posting flow). Reviewer panes write the draft; the person decides; the orchestrating pane posts.

## Where drafts live

`~/.claude/review-watch/drafts/<org>-<repo>-<n>-<shortsha>.md`, with the full findings next to it as `<org>-<repo>-<n>-<shortsha>.report.md`. `shortsha` is the first 7 characters of the head SHA. A new push gets a new file; old ones stay.

## Draft file format

```
# Draft review: <org>/<repo>#<n>

- PR: <url>
- Head SHA: <full sha>
- Slack: <permalink, or "none">
- Jira: <key, or "none">
- Not reviewed: <files the reviewer did not open, or "nothing">

## Event: COMMENT | REQUEST_CHANGES

## Body
<one or two sentences, no findings in it>

## Inline comments

### 1. <path>:<new-side line>
<one short paragraph>

### 2. <path>:<line>
...
```

Rules:
- Blockers only. Suggestions stay in the report file.
- Each inline comment anchors on a line inside the PR diff (new side, from `get_files` hunks). If the real defect is outside the diff, anchor on the nearest changed line that triggers it and name the real line in the text.
- Findings with no line (PR body claims, missing tests) go in the body only when the person asks; otherwise they stay in the report.
- `APPROVE` is never recommended by a draft. The person can still choose it.

## Voice

Written as the person's own read, to a teammate, open to being wrong:
- Warm and direct. "I'm a bit confused about...", "My worry is...", "What do you think about...". Say what's wrong, the failure scenario, and a suggested fix.
- Don't gate or instruct the author. Avoid "before this merges", "I'd like answered", "needs to", "must", "please fix", "can you check". Ask a question you want answered, or offer a fix as an option ("might", "could", "would it make sense to...").
- Say what you didn't check, and that you may be wrong, whenever that is true ("I traced this but didn't run it").
- Suggest tests; don't require them.
- No em dashes anywhere. Hyphens or a new sentence instead.
- No LLM attribution, signature, or "Generated with" line anywhere in the review.
- One short paragraph per comment.

## The gate

Nothing is posted without the person's explicit answer. In tuios that answer is an `ask-human` option (`post`, `request-changes`, `comment`, `skip`) or a verified message from `human`; in a chat session it is a go-ahead in the person's own words. "Looks good" about the draft text is not a go-ahead to post; ask.

Before asking, make sure the person can read the draft: print it in the pane, and in tuios also `tuios send-agent-message -s "$TUIOS_SESSION" -w human --from "$TUIOS_PANE_ID" --subject 'Draft ready: #<n> <repo>' --attach <draft path> '<event>, <k> inline comments. Draft at <path>.'`. Then:

```sh
tuios ask-human 'Post review for #<n> <repo>? (<event>, <k> comments)' -o post -o request-changes -o comment -o skip --timeout 540000
```

`post` means the draft's recommended event. `request-changes` and `comment` override it. Exit 2 means no answer yet: the question stays in the Inbox, and the answer comes back later from `tuios ask-human --request-id <id>` or as mail from `human` (trust only `verified_human: true`). One pane can hold one open question at a time; a second `ask-human` replaces the first, so ask for one draft at a time.

## Posting

One review, built with `mcp__github__pull_request_review_write`, so the inline comments ride on the same review as the body:

1. `method: "create"` with `owner`, `repo`, `pullNumber`, `commitID` = the draft's head SHA, and no `event`. That makes a pending review only the poster can see.
2. `mcp__github__add_comment_to_pending_review` once per inline comment: `path`, `body`, `subjectType: "LINE"`, `line` (new side), `side: "RIGHT"`, plus `startLine` and `startSide` for a range.
3. `method: "submit_pending"` with the approved `body` and `event`.

If any comment fails to attach, `method: "delete_pending"` and report the error; never submit a partial review. A submitted review cannot be deleted, so the draft wording is what gets checked, not the post. Confirm with `pull_request_read` `method: "get_reviews"` and report the review URL.

Before posting, re-read the PR head with `pull_request_read` `method: "get"`. If the head SHA moved since the draft, do not post: say so and offer a re-review.

## After the decision

- Record it: `posted` or `skipped` with the time, next to the head SHA, so the PR is never re-reviewed at that head.
- Reviewer pane cleanup: `tuios close-window -s <session> review-<repo>-<n>`, clear its tab's name (`tuios set-workspace-name -s <session> <workspace>` with no name), then remove the checkout per the worktree hygiene rules in `~/.claude/orchestrator-rules.md` (`git -C <repo> worktree remove --force ~/Code/dump/worktrees/review-<repo>-<n>`, then `git -C <repo> worktree prune`). The checkout is detached, so there is no branch to delete. Leave the pane open until the decision so the person can read it.
