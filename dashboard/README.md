# dashboard

A local page for the workflows the orchestrator agents run. `/` shows a card per workflow; each has its own page at `/w/<id>/`. The first is PR review: what is awaiting a decision, what is running, what has been posted, and open investigations.

It reads each workflow's state on every load and never writes to it: review's comes from overlord's store, which it only queries. It can send a workflow's own commands to its agent pane with `tuios queue`, as if you had typed them there; for review that is `tick`, `rereview <pr>` and `skip <pr>`. Decisions that post to GitHub stay in the pane.

## Run

```sh
python3 ~/Code/overlord/dashboard/server.py
```

Then open http://127.0.0.1:8787/. Python 3.9 or later, no dependencies. Run it in a tuios pane of its own so its log stays visible.

Settings come from the environment, or from `dashboard/.env` (gitignored; copy `.env.example`). Paths default to the repo's gitignored `state/` folder.

| Setting | Default | Meaning |
| --- | --- | --- |
| `GITHUB_HOST` | `https://github.com` | GitHub web host PR links point at, for GitHub Enterprise |
| `PORT` | `8787` | Port to listen on |
| `OVERLORD_DB` | `state/overlord.db` | overlord's store |
| `REVIEW_DRAFTS` | `state/review/drafts` | Folder the draft and report links read from |
| `DASHBOARD_LOG` | `state/dashboard/commands.jsonl` | Every command sent or refused |

## What it shows

Only what the state says. The dashboard never talks to GitHub; PR and review links open in your browser, and checking whether a PR moved or merged is the orchestrator's job on its next tick.

## Safety

- Listens on `127.0.0.1` only, and refuses requests whose `Host` is not `127.0.0.1:<port>` or `localhost:<port>`.
- Another site open in the browser cannot read its responses (same-origin policy), and a rebound DNS name fails the `Host` check.
- Commands are `POST` with a JSON body, accepted only when `Origin` is the dashboard's own and `Sec-Fetch-Site` is `same-origin`. The text queued is built from the workflow's allowlist and a PR present in its state; nothing typed in the browser reaches the pane.
- The target pane is the one the orchestrator recorded in its state (`pane`), checked against `tuios list-agents` before every send: same window, same conversation. One message at a time: a send is refused while one is waiting.
- File routes serve `.md` files directly inside a folder the workflow declares, as plain text.
- A strict Content-Security-Policy: no inline script, no framing.
- Known, not fixed: tuios types a queued message after whatever is half-typed in the target pane's input box and submits both. That happens with any queued message, not only the dashboard's.
- Text from the state and drafts is written to the page as text, never as HTML. A review link is kept only when it is https on the configured GitHub host.

## Layout

- `workflows/review.py`: the review workflow. A workflow has an `id`, a `title`, `files` (route name to folder), `load()`, `view(state)`, `summary(state)`, `commands` (name to whether it takes a PR), `command_keys(state)` and `pane(state)`.
- `server.py`: the HTTP server, routes and security checks.
- `commands.py`: command checks, the pane check, `tuios queue`, and the log.
- `static/`: one page for the overview and every workflow, drawn from the view the workflow returns.
- `tests/`: `python3 -m unittest discover -s tests`
