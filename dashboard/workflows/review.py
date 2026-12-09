"""Turn the review rows in overlord's store into the data the dashboard shows."""
from __future__ import annotations

import datetime
import json
import os
import re
import sqlite3
from typing import Callable, Optional
from urllib.parse import urlparse

DEFAULT_GITHUB_HOST = "https://github.com"
STAGES = ("awaiting", "running", "pending", "held")
COUNTS = (("awaiting", "awaiting you", True), ("running", "running", False), ("pending", "pending", False), ("held", "posted, held", False))
COLUMNS = ["stage", "verdict", "PR", "title", "inline", "head", "note", "", ""]
STAGE_TONE = {"awaiting": "warn", "running": "info"}
VERDICT_TONE = {"APPROVE": "ok", "REQUEST_CHANGES": "bad"}
COMMANDS = {"tick": False, "rereview": True, "skip": True}
CONFIRM = {
    "rereview": "Review {key} again from scratch? Its draft and reviewer session are dropped.",
    "skip": "Skip {key}? Nothing is posted, and its reviewer session and checkout are closed.",
}

DraftReader = Callable[[str], Optional[str]]
INVESTIGATION = "investigation"


def open_store(path: str) -> sqlite3.Connection:
    """Read-write without creating, though only ever read: a WAL database cannot be opened read-only once its
    last writer has closed and taken its -wal and -shm files with it."""
    db = sqlite3.connect(f"file:{path}?mode=rw", uri=True)
    db.row_factory = sqlite3.Row
    return db


def load_state(path: str) -> dict:
    """The store's review rows and settings. No database yet means nothing tracked."""
    if not os.path.exists(path):
        return {"meta": {}, "items": []}
    db = open_store(path)
    try:
        meta = {row["key"]: json.loads(row["value"])
                for row in db.execute("SELECT key, value FROM meta WHERE workflow = 'review'")}
        items = [dict(row) for row in db.execute("SELECT * FROM review_items ORDER BY updated")]
    finally:
        db.close()
    return {"meta": meta, "items": items}


def store_version(path: str) -> int:
    """The newest review event's id: it moves whenever the orchestrator changes anything."""
    if not os.path.exists(path):
        return 0
    db = open_store(path)
    try:
        return db.execute("SELECT coalesce(max(id), 0) FROM events WHERE workflow = 'review'").fetchone()[0]
    finally:
        db.close()


def first_event_since(path: str, key: str, since: str) -> Optional[dict]:
    """The first change to a PR after an ISO time, or None. Times are to the second, and an orchestrator takes
    longer than that to act on a command, so a change in the same second came before it."""
    if not os.path.exists(path):
        return None
    moment = parse_time(since)
    db = open_store(path)
    try:
        rows = db.execute("SELECT at, kind FROM events WHERE workflow = 'review' AND item = ? ORDER BY id", (key,))
        return next(({"at": row["at"], "kind": row["kind"]} for row in rows if parse_time(row["at"]) > moment), None)
    finally:
        db.close()


def parse_time(iso: str) -> datetime.datetime:
    return datetime.datetime.fromisoformat(iso.replace("Z", "+00:00"))


def read_text(path: str) -> Optional[str]:
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read()
    except OSError:
        return None


def pr_url(key: str, github_host: str = DEFAULT_GITHUB_HOST) -> Optional[str]:
    """The PR's web address, or None for a key that does not name a numbered PR."""
    repo, number = key.split("#")
    if not number.isdigit():
        return None
    return f"{github_host}/{repo}/pull/{number}"


def safe_review_url(url: Optional[str], github_host: str) -> Optional[str]:
    """The URL when it is an https link on the GitHub host, else None, so a state value cannot become a script link."""
    if not isinstance(url, str):
        return None
    parsed, host = urlparse(url), urlparse(github_host)
    if parsed.scheme != "https" or parsed.netloc != host.netloc:
        return None
    return url


def draft_facts(text: Optional[str]) -> tuple[Optional[str], Optional[int]]:
    """The draft's event and how many inline comments it carries."""
    if text is None:
        return None, None
    event = re.search(r"^## Event:\s*(\w+)", text, re.M)
    parts = text.split("## Inline comments", 1)
    inline = len(re.findall(r"^### ", parts[1], re.M)) if len(parts) == 2 else 0
    return (event.group(1) if event else None), inline


def in_stage(state: dict, stage: str) -> list[dict]:
    return [item for item in state["items"] if item["stage"] == stage]


def decision_order(awaiting: list[dict]) -> list[dict]:
    """Oldest first, except that each PR is followed by the awaiting PRs stacked on it."""
    keys = {item["key"] for item in awaiting}
    stacked: dict[Optional[str], list] = {}
    for item in awaiting:
        base = item.get("stacked_on")
        stacked.setdefault(base if base in keys else None, []).append(item)
    ordered: list[dict] = []

    def place(base: Optional[str]) -> None:
        for item in stacked.get(base, []):
            ordered.append(item)
            place(item["key"])

    place(None)
    return ordered


def _row(item: dict, read_draft: DraftReader, github_host: str) -> dict:
    repo, number = item["key"].split("#")
    draft = item.get("draft")
    event, inline = draft_facts(read_draft(draft)) if draft and item["stage"] in ("awaiting", "held") else (None, None)
    return {
        "key": item["key"],
        "repo": repo,
        "number": int(number) if number.isdigit() else number,
        "url": pr_url(item["key"], github_host),
        "stage": item["stage"],
        "verdict": item.get("verdict") or event,
        "title": item.get("title") or "",
        "inline": inline,
        "head": item.get("head"),
        "stacked_on": item.get("stacked_on"),
        "posted": item.get("posted"),
        "started": item.get("started"),
        "review_url": safe_review_url(item.get("review_url"), github_host),
        "draft": os.path.basename(draft) if draft else None,
    }


def build_rows(state: dict, read_draft: DraftReader = read_text,
               github_host: str = DEFAULT_GITHUB_HOST) -> list[dict]:
    """Every PR with something open, in the order the orchestrator reports them."""
    ordered = decision_order(in_stage(state, "awaiting")) + [
        item for stage in ("running", "pending", "held") for item in in_stage(state, stage)]
    return [_row(item, read_draft, github_host) for item in ordered]


def past_reviews(state: dict, github_host: str = DEFAULT_GITHUB_HOST) -> list[dict]:
    """Reviews with nothing open any more, newest first."""
    past = []
    for item in in_stage(state, "done"):
        if item.get("outcome") == INVESTIGATION:
            continue
        past.append({
            "key": item["key"],
            "url": pr_url(item["key"], github_host),
            "title": item.get("title") or "",
            "verdict": item.get("verdict"),
            "outcome": item.get("outcome") or ("posted" if item.get("posted") else ""),
            "when": item["updated"],
        })
    return sorted(past, key=lambda entry: entry["when"], reverse=True)


def investigations(state: dict) -> list[dict]:
    """Investigations whose session is still open: reviewer sessions looking into more than one PR, newest first."""
    rows = []
    for item in in_stage(state, "done"):
        if item.get("outcome") != INVESTIGATION or not item.get("session"):
            continue
        report = item.get("report")
        rows.append({
            "key": item["key"],
            "title": item.get("title") or "",
            "session": item["session"],
            "head": item.get("head"),
            "at": item["updated"],
            "report": os.path.basename(report) if report else None,
        })
    return sorted(rows, key=lambda entry: entry["at"], reverse=True)


def snapshot(state: dict, generated: str, read_draft: DraftReader = read_text,
             github_host: str = DEFAULT_GITHUB_HOST) -> dict:
    """Everything the page needs, as one JSON-ready dict."""
    rows = build_rows(state, read_draft, github_host)
    return {
        "generated": generated,
        "counts": {stage: sum(1 for row in rows if row["stage"] == stage) for stage in STAGES},
        "rows": rows,
        "past": past_reviews(state, github_host),
        "investigations": investigations(state),
    }


def iso_now() -> str:
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def clock(iso: Optional[str]) -> str:
    """Local wall-clock time of an ISO timestamp."""
    if not iso:
        return "never"
    try:
        moment = parse_time(iso)
    except ValueError:
        return iso
    return moment.astimezone().strftime("%H:%M:%S")


def _short(sha: Optional[str]) -> str:
    return (sha or "")[:7]


def _verdict(verdict: Optional[str]):
    if not verdict:
        return None
    return {"text": verdict.replace("_", " "), "style": "pill", "tone": VERDICT_TONE.get(verdict)}


def _joined(items: list, separator: str = " · ") -> list:
    out: list = []
    for item in items:
        if out:
            out.append(separator)
        out.append(item)
    return out


def _note(row: dict) -> str:
    notes = []
    if row["stacked_on"]:
        notes.append("stacked on #" + row["stacked_on"].split("#")[1])
    if row["stage"] == "held" and row["posted"]:
        notes.append("posted " + row["posted"][:10])
    if row["stage"] == "running" and row["started"]:
        notes.append("started " + clock(row["started"]))
    if row["stage"] == "pending":
        notes.append("waiting for a slot")
    return ", ".join(notes)


def _actions(row: dict) -> list:
    if row["stage"] not in ("awaiting", "held"):
        return []
    return [{"text": name, "action": {"command": name, "key": row["key"]}, "confirm": CONFIRM[name].format(key=row["key"])}
            for name in ("rereview", "skip")]


def _links(row: dict) -> list:
    links = [{"text": "PR", "href": row["url"]}] if row["url"] else []
    if row["review_url"]:
        links.append({"text": "review", "href": row["review_url"]})
    if row["draft"]:
        links.append({"text": "agent draft", "file": "drafts/" + row["draft"]})
    return _joined(links)


def layout(data: dict) -> dict:
    """The snapshot as the generic view the page draws: a stamp, counts, notes and sections of rows."""
    counts = [{"label": label, "value": data["counts"][key], "hot": hot and data["counts"][key] > 0}
              for key, label, hot in COUNTS]
    notes = []
    stamp = f"State read {clock(data['generated'])}."
    by_repo: dict[str, list] = {}
    for row in data["rows"]:
        by_repo.setdefault(row["repo"], []).append({"cells": [
            {"text": row["stage"], "style": "pill", "tone": STAGE_TONE.get(row["stage"])},
            _verdict(row["verdict"]),
            {"text": f"#{row['number']}", "href": row["url"], "style": "strong"},
            row["title"],
            "" if row["inline"] is None else str(row["inline"]),
            {"text": _short(row["head"]), "style": "code"},
            {"text": _note(row), "style": "muted"},
            _links(row),
            _actions(row),
        ]})
    sections = [{"title": repo, "columns": COLUMNS, "rows": rows} for repo, rows in by_repo.items()]
    if not sections:
        notes.append("No PRs tracked.")
    if data["investigations"]:
        sections.append({"title": f"Investigations ({len(data['investigations'])})", "collapsed": True,
                         "columns": ["key", "title", "session", "head", "started", ""],
                         "rows": [{"cells": [
                             {"text": item["key"], "style": "strong"},
                             item["title"],
                             {"text": item["session"] or "", "style": "code"},
                             {"text": _short(item["head"]), "style": "code"},
                             {"text": item["at"][:10], "style": "muted"},
                             {"text": "report", "file": "drafts/" + item["report"]} if item["report"] else None,
                         ]} for item in data["investigations"]]})
    if data["past"]:
        sections.append({"title": f"Review history ({len(data['past'])})", "collapsed": True,
                         "columns": ["PR", "title", "verdict", "outcome"],
                         "rows": [{"cells": [
                             {"text": item["key"], "href": item["url"], "style": "strong"},
                             item["title"],
                             _verdict(item["verdict"]),
                             {"text": " ".join(filter(None, [item["outcome"], item["when"][:10]])), "style": "muted"},
                         ]} for item in data["past"]]})
    return {"stamp": stamp, "actions": [{"text": "tick", "action": {"command": "tick"}}],
            "counts": counts, "notes": notes, "sections": sections}


class Review:
    """The review workflow: its rows in overlord's store and the reviewers' drafts."""

    id = "review"
    title = "PR reviews"
    commands = COMMANDS

    def __init__(self, db_path: str, drafts_dir: str, github_host: str):
        self.db_path = db_path
        self.files = {"drafts": drafts_dir}
        self.github_host = github_host

    def load(self) -> dict:
        return load_state(self.db_path)

    def version(self) -> int:
        return store_version(self.db_path)

    def outcome(self, key: str, since: str) -> Optional[dict]:
        return first_event_since(self.db_path, key, since)

    def pane(self, state: dict):
        return state["meta"].get("pane")

    def command_keys(self, state: dict) -> set:
        """PRs a rereview or skip may name: those with a decision open or a session held."""
        return {item["key"] for item in state["items"] if item["stage"] in ("awaiting", "held")}

    def view(self, state: dict) -> dict:
        return layout(snapshot(state, iso_now(), github_host=self.github_host))

    def summary(self, state: dict) -> list:
        return self.view(state)["counts"]
