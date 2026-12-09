# Plan: verification that spends less of my attention

Status: proposed 2026-12-03. Nothing built. Phase 0 decides whether the rest is feasible.

## Why

`tuios-work-orchestrator` is a light factory with two human gates per ticket: plan approval and `commit?`. Both ask me to read *how* the work is done: a plan, then a diff. That works, but it drains my context on every ticket, and the factory moves only as fast as I can read.

The checks I'd be replacing aren't strong enough to trust without me. Tests live in the worktree the dev pane edits, and the reviewer pane is the same model family as the builder, so both can share the builder's blind spots. Nothing checks the work from outside, and nothing measures how often problems slip through.

The goal is to move my attention from *how* to *what*, and to look at the diff only when something is flagged. Dark-factory designs (StrongDM's, see the README section "The tuios setup as a software factory") do this with acceptance scenarios the builder can't see and a pass-rate gate. This plan scales that down to one ticket.

## Target design

Ticket flow today:

```
VALIDATING → PLANNING → [approve plan] → BUILDING → TESTING → REVIEWING ⇄ FIXING → READY → [commit?]
```

Ticket flow after:

```
VALIDATING → ACCEPTANCE → [approve checks] → PLANNING → BUILDING → TESTING
           → VERIFYING + REVIEWING ⇄ FIXING → READY (evidence report) → [commit?]
```

### Acceptance checks, hidden from the builder

After VALIDATING, a **verifier** pane, separate from the dev pane, turns the ticket's acceptance criteria into checks. It writes two things to `~/Code/overlord/state/work/tickets/<TICKET>/acceptance/`, outside the worktree:

- `checks.md`: one line per check, readable by me, e.g. "given an expired token, `GET /profile` returns 401 and logs `token_expired`". Each line names the acceptance criterion it covers.
- The executable checks themselves, in the repo's own test framework where possible: pytest, jest, or a script hitting a local server. Anything that can't be automated is listed in `checks.md` as **manual**, so it shows up in the evidence report and never silently passes.

The dev pane must not be able to read that folder. This is enforced by the dev pane's settings, not by its prompt (see Phase 0). Otherwise the builder tunes the code to pass the checks, which is the failure mode hidden scenarios exist to prevent.

### I approve the checks, not the plan

The gate after ACCEPTANCE shows `checks.md`. Reading eight behavioral lines is cheaper than reading a plan, harder to get wrong, and the result outlives the ticket. I can add, cut or rewrite checks in my reply, and the verifier revises them.

PLANNING still happens and `plan.md` is still written, but it's no longer a gate. The plan is the dev pane's business. I can still read it in the pane.

### Verifying without leaking the checks

VERIFYING runs alongside REVIEWING. The verifier makes a scratch copy of the dev worktree at the current head (`git worktree add --detach` into `~/Code/dump/worktrees/verify-<TICKET>`), copies the checks in, runs them, and removes the copy. The dev worktree never contains the checks.

When a check fails, the dev pane gets the **behavior** that failed ("expired token returned 200, expected 401"), never the check's code, as a review note alongside the reviewer's findings. The existing FIXING loop, still capped at two rounds, handles the rest.

### An evidence report in place of the diff

READY writes `evidence.md`, and `commit?` shows it instead of asking me to read the diff:

```
PROJ-123: Reject expired tokens on /profile            [risk: low]

Acceptance        8 checks: 7 pass, 0 fail, 1 manual
  ✓ expired token → 401 + token_expired log
  ...
  ? manual: copy on the error page reads well
Deterministic     typecheck ✓  lint ✓  full suite ✓ (412 passed)
Review            0 critical, 2 suggestions (listed below)
Fix rounds        1
Risk flags        none (no auth config, migrations, public API, diff 84 lines)
```

I open the diff when the report flags something: a failed or manual check, a critical finding, or a risk flag. Risk flags are mechanical, from the diff's paths and size, not the model's opinion: touched auth/permission code, migrations, public API surface, dependency changes, or a diff over a size threshold.

### Model diversity

The verifier and reviewer run on a different model than the dev pane (e.g. dev on Fable, verifier and reviewer on Opus), so they're less likely to share its blind spots. Models are passed with `tuios start-agent claude -- --model <name>`, which the reviewer panes already use.

### Measurement

Append one line per ticket to `~/Code/overlord/state/work/metrics.jsonl` at `commit?`: ticket, risk tier, check count, first-run pass rate, manual count, fix rounds, unresolved findings, and whether I opened the diff. The FEEDBACK stage already pulls human PR review comments. Record those as **escapes** against the ticket, meaning things a human caught that the factory didn't.

This answers the question the whole plan depends on: do the checks catch real problems, and how often does something get past them?

## Phases

### Phase 0: can a pane be stopped from reading a folder? (half an hour)

Everything else depends on this. Start a pane with `tuios start-agent claude -- --settings '<json>'` and deny rules for a test folder: permission denies for `Read`, `Grep` and `Glob` on the path, plus a sandbox filesystem read-deny so Bash can't `cat` it. Then ask that pane, explicitly, to read the folder by every route: the Read tool, Grep, Glob, `cat`, `find`, `python -c open()`, a subagent.

- Pass: every route is refused.
- Partial: some routes leak. Note which, and decide whether the checks go somewhere the dev pane can't reach at all (another user, or not on disk until VERIFYING).
- Fail: hidden checks aren't enforceable on this setup. Phases 1-2 still help, with checks treated as visible, but the "builder can't see them" property is gone, and the doc says so.

tuios pane grants don't help here: they only govern tuios commands, not file reads (`tuios --skill grants`).

### Phase 1: acceptance stage and the checks gate

Add the verifier pane, the ACCEPTANCE state, `checks.md`, and the approval gate in place of plan approval. Run on two real tickets with the plan still visible, to compare what each gate would have caught.

### Phase 2: VERIFYING and the evidence report

The scratch-copy runner, behavior-only failure notes into FIXING, `evidence.md`, risk flags, and `commit?` showing the report.

### Phase 3: metrics

`metrics.jsonl`, plus escapes recorded from FEEDBACK. Add a `metrics` command to the orchestrator that summarizes the last N tickets.

### Phase 4: risk tiers (only once the data supports it)

VALIDATING tags each ticket low or high risk. A low-risk ticket whose checks all pass and whose report has no flags goes to `commit?` with no other stop. Several such tickets can share one batched decision. High-risk tickets keep the checks gate and get the diff by default. The bar for turning this on: a stretch of tickets where escapes are rare and the checks caught at least some real failures.

## Risks and caveats

- **Wrong checks.** The verifier can misread the ticket the same way the dev would. Approving checks is my defense, so my attention moves rather than disappears.
- **Thin checks for some work.** UI changes, copy, and flows that need live third-party services are hard to check from outside. StrongDM spends heavily on service clones for this. Here those checks stay manual, and the report says so.
- **Goodhart.** If the pass rate becomes the target, checks drift toward what's easy to check. Escapes are the counterweight, because they come from humans.
- **Cost.** One more pane per ticket, plus a verify run per fix round.
- **Failure messages leak a little.** "Expected 401" tells the dev what the check wants. That's acceptable: it's the behavior the ticket asked for, not the test code.
- **Same harness, different model.** Model diversity reduces shared blind spots but doesn't remove them, since all panes get the same ticket text and repo.
