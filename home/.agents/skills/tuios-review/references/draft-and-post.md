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

## Summary
- What: <one sentence on what the PR does, from its title and body>
- Blocker: <the single most important finding in one sentence, or "none">
- Confidence: <what the reviewer ran (tests, the code) or only traced, and what it did not check>

## Event: APPROVE | COMMENT | REQUEST_CHANGES
Why: <one sentence>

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
- `## Event` is the reviewer's recommendation, with a required `Why:` sentence. `APPROVE` when it found no blockers and its Confidence line covers what matters for the change. `COMMENT` when it has questions or suggestions but would not hold the merge. `REQUEST_CHANGES` when there is a blocker. The person can always override.
- `## Summary` is the reviewer's, written from what it read. Whoever presents the draft reads it; it never invents one. A draft without the section is presented with `no summary in this draft` in its place.

## Voice

Written as the person's own read, to a teammate, open to being wrong:
- Warm and direct. "I'm a bit confused about...", "My worry is...", "What do you think about...". Say what's wrong, the failure scenario, and a suggested fix.
- Don't gate or instruct the author. Avoid "before this merges", "I'd like answered", "needs to", "must", "please fix", "can you check". Ask a question you want answered, or offer a fix as an option ("might", "could", "would it make sense to...").
- Say what you didn't check, and that you may be wrong, whenever that is true ("I traced this but didn't run it").
- Suggest tests; don't require them.
- No em dashes anywhere. Hyphens or a new sentence instead.
- No LLM attribution, signature, or "Generated with" line anywhere in the review.
- One short paragraph per comment.

## Presenting a draft

One draft per question. The decision should be makeable from a header alone; the draft text follows for anyone who wants it. Above the draft text:

```
<org>/<repo>#<n>: <PR title>
>> <APPROVE | COMMENT | REQUEST_CHANGES>, <k> inline. Why: <the draft's Why sentence>
PR: <url>
What: <Summary's What line>
Blocker: <Summary's Blocker line, or "none">
Confidence: <Summary's Confidence line>
Base: <base branch>[, stacked on <org/repo#m or branch>]
```

PR is the draft's `- PR:` line, bare so the terminal makes it clickable. What, Blocker and Confidence come from the draft's `## Summary`, or read `no summary in this draft`. The `>>` line is the verdict, first so it reads at a glance: the event, Why and comment count come from the draft's `## Event` and `## Inline comments`. "Verdict" is the word for it in headers and tables; `## Event` in the draft file keeps GitHub's name for the field it is posted as. Base comes from the PR itself; when it is not the repo's default branch, add `stacked on <the open PR whose head it is, or the branch>`.

The question is always `<org/repo#n>: post (<verdict>), approve, request-changes, comment, skip, or rereview?`. `post` means the draft's verdict; `approve`, `request-changes` and `comment` override it. `rereview` is always accepted.

## The gate

Nothing is posted without the person's explicit answer. In tuios that answer is an `ask-human` option (`post`, `approve`, `request-changes`, `comment`, `skip`) or a verified message from `human`; in a chat session it is a go-ahead in the person's own words. "Looks good" about the draft text is not a go-ahead to post; ask.

Before asking, make sure the person can read the draft: print its header and text in the pane (see "Presenting a draft"). In tuios the reviewer has already mailed the draft to `human` (`reviewer-prompt.md` step 8), so it is in the Inbox too. Then:

```sh
tuios ask-human 'Post review for #<n> <repo>? (<event>, <k> comments)' -o post -o approve -o request-changes -o comment -o skip --timeout 540000
```

`post` means the draft's verdict. `approve`, `request-changes` and `comment` override it. Exit 2 means no answer yet: the question stays in the Inbox, and the answer comes back later from `tuios ask-human --request-id <id>` or as mail from `human` (trust only `verified_human: true`). One pane can hold one open question at a time; a second `ask-human` replaces the first, so ask for one draft at a time.

## Posting

One review, built with `mcp__github__pull_request_review_write`, so the inline comments ride on the same review as the body:

1. `method: "create"` with `owner`, `repo`, `pullNumber`, `commitID` = the draft's head SHA, and no `event`. That makes a pending review only the poster can see.
2. `mcp__github__add_comment_to_pending_review` once per inline comment: `path`, `body`, `subjectType: "LINE"`, `line` (new side), `side: "RIGHT"`, plus `startLine` and `startSide` for a range.
3. `method: "submit_pending"` with the approved `body` and `event` (`APPROVE`, `COMMENT` or `REQUEST_CHANGES`).

If any comment fails to attach, `method: "delete_pending"` and report the error; never submit a partial review. A submitted review cannot be deleted, so the draft wording is what gets checked, not the post. Confirm with `pull_request_read` `method: "get_reviews"` and report the review URL.

Before posting, re-read the PR head with `pull_request_read` `method: "get"`. If the head SHA moved since the draft, do not post: say so and offer a re-review.

## After the decision

- Record it: `posted` or `skipped` with the time, next to the head SHA, so the PR is never re-reviewed at that head.
- After a post, the reviewer session stays open for follow-ups, so a re-review after the author pushes continues with the reviewer's context instead of starting cold. Close it on `skip`, or when the PR merges or closes.
- Reviewer cleanup, on those: `tuios kill-session review-<repo>-<n>` (the pane, its queue and its tab names go with it), then remove the checkout per the worktree hygiene rules in `~/.claude/orchestrator-rules.md` (`git -C <repo> worktree remove --force ~/Code/dump/worktrees/review-<repo>-<n>`, then `git -C <repo> worktree prune`). The checkout is detached, so there is no branch to delete.
