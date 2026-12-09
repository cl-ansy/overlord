"""Sending a workflow's commands to its agent pane with tuios queue, and the log of what was sent."""
from __future__ import annotations

import json
import os
import re
import subprocess
import threading
from typing import Optional

KEY_PATTERN = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+#[0-9]+")
BODY_FIELDS = {"command", "key"}
HARNESS = "claude-code"
TUIOS_TIMEOUT_S = 10
RECENT = 10
NOT_RECORDED = "the orchestrator has not recorded its pane yet: type anything in its pane once"
PANE_CHANGED = "the pane changed since the orchestrator recorded it"


class CommandError(Exception):
    pass


def origin_ok(origin: Optional[str], fetch_site: Optional[str], port: int) -> bool:
    """A request from the dashboard's own page. Browsers set both headers; a page cannot forge them."""
    same = origin in (f"http://127.0.0.1:{port}", f"http://localhost:{port}")
    return same and fetch_site in (None, "same-origin")


def prompt_text(workflow, state: dict, body) -> str:
    """The text to queue, built only from the workflow's allowlist and a key present in its state."""
    if not isinstance(body, dict) or set(body) - BODY_FIELDS:
        raise CommandError("unexpected request")
    name, key = body.get("command"), body.get("key")
    if name not in workflow.commands:
        raise CommandError("unknown command")
    if not workflow.commands[name]:
        if key is not None:
            raise CommandError(f"{name} takes no PR")
        return name
    if not isinstance(key, str) or not KEY_PATTERN.fullmatch(key) or key not in workflow.command_keys(state):
        raise CommandError("not a PR this workflow can act on")
    return f"{name} {key}"


def tuios(args: list, run=subprocess.run) -> dict:
    done = run(["tuios", *args], capture_output=True, text=True, timeout=TUIOS_TIMEOUT_S)
    if done.returncode != 0:
        detail = (done.stderr or done.stdout).strip()
        raise CommandError(detail.splitlines()[0] if detail else "tuios failed")
    return json.loads(done.stdout)


def pane_session(pane) -> Optional[str]:
    """The tuios session commands go to, or None when the orchestrator has not recorded its pane."""
    if isinstance(pane, dict) and isinstance(pane.get("session"), str) and pane.get("window_id"):
        return pane["session"]
    return None


def check_pane(pane, agents: list) -> None:
    """The recorded pane still runs the same agent conversation that recorded it."""
    if not isinstance(pane, dict) or not pane.get("window_id"):
        raise CommandError(NOT_RECORDED)
    for agent in agents:
        if agent.get("window_id") == pane["window_id"]:
            if agent.get("harness_id") != HARNESS:
                raise CommandError(f"{PANE_CHANGED}: harness_id is {agent.get('harness_id')!r}, expected {HARNESS!r}")
            if agent.get("agent_session_id") != pane.get("agent_session_id"):
                raise CommandError(f"{PANE_CHANGED}: agent_session_id recorded {pane.get('agent_session_id')!r}, "
                                   f"tuios reports {agent.get('agent_session_id')!r}")
            return
    raise CommandError("the orchestrator's pane is gone")


def send(pane, text: str, run=subprocess.run) -> str:
    """Queue text for the pane, one message at a time. Returns the queue entry's id."""
    if not isinstance(pane, dict) or not isinstance(pane.get("session"), str):
        raise CommandError(NOT_RECORDED)
    session = pane["session"]
    check_pane(pane, tuios(["list-agents", "-s", session, "--json"], run)["agents"])
    window = pane["window_id"]
    if tuios(["queue", "ls", "-s", session, "-w", window, "--json"], run)["entries"]:
        raise CommandError("a message is already waiting for that pane")
    return tuios(["queue", "-s", session, "-w", window, "--json", "--", text], run)["id"]


def queue_states(pane, run=subprocess.run) -> Optional[dict]:
    """Queue entry id to state for the pane, or None when tuios cannot say. An id that is gone was taken."""
    try:
        entries = tuios(["queue", "ls", "-s", pane["session"], "-w", pane["window_id"], "--json"], run)["entries"]
    except (CommandError, KeyError, TypeError, ValueError, OSError, subprocess.SubprocessError):
        return None
    return {entry["id"]: entry["state"] for entry in entries}


def status(entry: dict, states: Optional[dict], outcome: Optional[dict] = None) -> str:
    """Refused, done (the first state change on its key since it was sent), or where tuios has it."""
    if entry.get("error"):
        return "refused: " + entry["error"]
    if outcome:
        return f"done: {outcome['kind']} {outcome['at'][11:19]}"
    if states is None:
        return "sent, status unknown"
    return states.get(entry["queue_id"], "taken")


class CommandLog:
    """Append-only JSON lines: every command sent or refused."""

    def __init__(self, path: str):
        self.path = path
        self.lock = threading.Lock()

    def append(self, entry: dict) -> None:
        with self.lock:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path, "a", encoding="utf-8") as handle:
                handle.write(json.dumps(entry) + "\n")

    def recent(self, workflow_id: str) -> list:
        try:
            with open(self.path, encoding="utf-8") as handle:
                lines = handle.readlines()
        except FileNotFoundError:
            return []
        entries = [json.loads(line) for line in lines if line.strip()]
        return [entry for entry in entries if entry.get("workflow") == workflow_id][-RECENT:][::-1]
