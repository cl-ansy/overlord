# Adding a workflow

A workflow is an orchestrator agent that runs the work and a dashboard adapter that shows it. They share one contract and nothing else: the agent never knows the dashboard exists.

## The contract

- **State.** Rows in overlord's store (`state/overlord.db`), changed only by the orchestrator through `overlord <workflow> <command>`. Each command checks the transition and logs an event, also appended to `state/<workflow>/events.jsonl`. `state/` is gitignored and the pre-commit hook refuses it, because state holds work content. Work still keeps `state/work/state.json` until it moves to the store.
- **Pane.** On tuios, the orchestrator keeps its own address as `pane` (`overlord <workflow> pane`) ("Your own pane" in `home/.claude/orchestrator-rules.md`, which every orchestrator reads on its first turn).
- **Commands.** The words the orchestrator accepts typed in its pane (`tick`, `skip <key>`, ...). The dashboard can send only an allowlisted subset, and only with keys present in state.
- **Files.** Anything worth reading in the browser (drafts, reports) goes in a folder under `state/<workflow>/`. The dashboard serves `.md` files from folders the adapter names.

## Store side

1. In `overlord.py`: a migration appended to `MIGRATIONS` with the workflow's table, its stages and transitions, and its commands under `overlord <workflow>`. Tests in `tests/test_overlord.py`.

## Agent side

1. `home/.claude/agents/<workflow>-orchestrator.md`: its stages and the `overlord` command for each change, the commands it accepts, and a first-turn line to read the orchestrator rules.
2. `home/.agents/skills/<workflow>/SKILL.md`: a pointer that prints the start command, `claude --agent <workflow>-orchestrator status`, so the first turn runs on launch and records the pane.
3. Worker panes that read untrusted input start with `--grants read,write`, so they cannot type into the orchestrator's pane, and with `--disallowedTools 'Bash(overlord:*)'`, so state stays the orchestrator's.
4. Add the agent and skill to `README.md`.

## Dashboard side

1. `dashboard/workflows/<workflow>.py`, the same shape as `review.py`: `id`, `title`, `files`, `commands`, `load()` (reads only), `view(state)`, `summary(state)`, `command_keys(state)`, `pane(state)`. `view` returns the generic counts, notes and sections, so the page, server and command checks need no change.
2. Register it in `server.main()` next to `Review`. It gets a card on `/` and its own page at `/w/<id>/`.
3. Tests against sample rows, as in `tests/test_review.py`, and one against a database the CLI wrote.
