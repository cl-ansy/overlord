---
name: handoff
description: Write a session handoff doc that lets a future agent (or the user) resume long, exploratory work cold. Captures what was done, current working-tree/branch state, decisions and open threads, tickets filed, and a ready-to-paste resume prompt. Invoke when the user says "handoff", "write a handoff", "summarize this session for later", "hand this off", or "make a doc to pick this up tomorrow". Best after a deep investigation or multi-step work session where context would otherwise be lost.
---

Write a handoff document so this work can be resumed cold - by a future agent, a
teammate, or the user weeks later - without re-deriving everything.

## Where it goes

Default to the project's gitignored working-docs dir if one exists (check
`.gitignore` for `.docs/`, `.notes/`, `docs/scratch/`, etc.). If none exists,
ask the user where it should live - do NOT drop it in a tracked path without
asking, since handoffs often reference internal state, tickets, and
in-progress/experimental code that shouldn't be committed. Name it clearly, e.g.
`SESSION-HANDOFF-<topic>.md`. After writing, verify it's gitignored if it landed
in a scratch dir (`git check-ignore <path>`), and tell the user the path.

## What makes a handoff good

A handoff is not a transcript and not a summary of conclusions - it's an
**operational restart kit**. The test: could someone with zero memory of this
session resume the actual work from this doc alone? That means state and
next-actions, not just narrative. Include only what's true; mark hypotheses as
hypotheses (don't launder guesses into facts).

## Structure (adapt to the work; omit sections that don't apply)

1. **What this is** - one paragraph: the task/feature, its ID/ticket, and the
   goal. Enough for someone who's never seen it.
2. **What happened this session** - the substantive moves, in order. Link to any
   deeper analysis docs rather than duplicating them.
3. **Current working-tree / branch state** - THE most important section for
   resuming. Be exact: branch name; what's staged vs unstaged vs untracked; which
   files were changed and whether they're production-ready, experimental, or
   reverted; whether anything was committed/pushed. Note stale-staging gotchas
   (files edited after `git add`). If nothing was committed, say so explicitly.
4. **Key findings** - especially anything proven by test/repro vs assumed. Mark
   the difference. Record ruled-out hypotheses so they aren't re-chased.
5. **Decisions made and NOT yet made** - open forks with the tradeoffs, so the
   next person picks up the actual decision, not a blank page.
6. **Tickets / external artifacts filed** - IDs, titles, parent epics, and any
   project conventions used (so follow-ups match).
7. **Open / not-yet-done work** - explicit TODO list, including things that
   *should* exist but don't yet (untracked bugs, missing tickets).
8. **Resume prompt** - a ready-to-paste block a future agent can run verbatim.
   It should: point at the docs to read first; state the problem and the current
   leading direction; give the validation bar ("done means X"); and restate hard
   constraints (git/no-commit rules, test env, conventions). Write it in the
   second person as an instruction to the future agent. Write this LAST, after
   all other sections are settled - it summarizes them, so it drifts out of sync
   if you write it early and then keep appending. If you DO add or change
   sections after writing it, re-read and reconcile the prompt before finishing;
   the prompt and the body must not contradict each other (e.g. "three options"
   in the prompt when the body now lists four). Have the prompt tell the agent to
   read the detailed sections for caveats it only summarizes, so the body stays
   the source of truth.

## Method

- Reconstruct state from the actual session, not memory of intent - if unsure
  what's staged or committed, run `git status` / `git diff --stat` and report
  what's really there.
- Prefer linking to existing analysis/notes docs over restating them; the
  handoff is the index + state, the analysis docs are the depth.
- Keep the resume prompt self-contained: someone should be able to paste it into
  a fresh session with no other context and get moving.
- Don't invent tidy conclusions. If the session ended mid-investigation with an
  unresolved fork, the handoff's job is to hand off *the fork*, cleanly stated.
