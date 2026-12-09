"""Turn the review orchestrator's state file into the data the dashboard shows."""
from __future__ import annotations

import datetime
import json
import os
import re
from typing import Callable, Optional
from urllib.parse import urlparse

DEFAULT_GITHUB_HOST = "https://github.com"
EVENT_OF = {"approve": "APPROVE", "request-changes": "REQUEST_CHANGES", "comment": "COMMENT"}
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


def load_state(path: str) -> dict:
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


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


def _row(key: str, stage: str, entry: dict, head: Optional[str], verdict: Optional[str],
         inline: Optional[int], github_host: str, posted: Optional[str] = None) -> dict:
    repo, number = key.split("#")
    draft = entry.get("draft")
    return {
        "key": key,
        "repo": repo,
        "number": int(number) if number.isdigit() else number,
        "url": pr_url(key, github_host),
        "stage": stage,
        "verdict": verdict,
        "title": entry.get("title") or "",
        "inline": inline,
        "head": head,
        "stacked_on": entry.get("stacked_on"),
        "posted": posted,
        "started": entry.get("started"),
        "review_url": safe_review_url(entry.get("review_url"), github_host),
        "draft": os.path.basename(draft) if draft else None,
    }


def build_rows(state: dict, read_draft: DraftReader = read_text,
               github_host: str = DEFAULT_GITHUB_HOST) -> list[dict]:
    """Every PR with something open, in the order the orchestrator reports them."""
    reviewed = state.get("reviewed", {})
    rows = []
    for key in state.get("awaiting", []):
        entry = reviewed.get(key, {})
        event, inline = draft_facts(read_draft(entry["draft"])) if entry.get("draft") else (None, None)
        rows.append(_row(key, "awaiting", entry, entry.get("head"), event, inline, github_host))
    for key, run in state.get("running", {}).items():
        rows.append(_row(key, "running", run, run.get("head"), None, None, github_host))
    for item in state.get("pending", []):
        rows.append(_row(item["key"], "pending", {}, None, None, None, github_host))
    for key, hold in state.get("held", {}).items():
        entry = reviewed.get(key, {})
        _, inline = draft_facts(read_draft(entry["draft"])) if entry.get("draft") else (None, None)
        decision = hold.get("decision")
        rows.append(_row(key, "held", entry, hold.get("head"), EVENT_OF.get(decision, decision), inline, github_host,
                         hold.get("posted")))
    return rows


def past_reviews(state: dict, open_keys: set[str], github_host: str = DEFAULT_GITHUB_HOST) -> list[dict]:
    """Reviews with nothing open any more, newest first."""
    past = []
    for key, entry in state.get("reviewed", {}).items():
        if key in open_keys:
            continue
        decision = entry.get("decision")
        when = entry.get("merged") or entry.get("posted") or entry.get("skipped") or entry.get("at") or ""
        outcome = "merged" if entry.get("merged") else "posted" if entry.get("posted") else "skipped" if entry.get("skipped") else ""
        past.append({
            "key": key,
            "url": pr_url(key, github_host),
            "title": entry.get("title") or "",
            "verdict": EVENT_OF.get(decision, decision),
            "outcome": outcome,
            "when": str(when),
        })
    return sorted(past, key=lambda item: item["when"], reverse=True)


def investigations(state: dict) -> list[dict]:
    """Open investigations: reviewer sessions looking into something other than a single PR, newest first."""
    rows = []
    for key, entry in state.get("investigations", {}).items():
        report = entry.get("report")
        rows.append({
            "key": key,
            "title": entry.get("title") or "",
            "session": entry.get("session"),
            "head": entry.get("head"),
            "at": str(entry.get("at") or ""),
            "report": os.path.basename(report) if report else None,
        })
    return sorted(rows, key=lambda item: item["at"], reverse=True)


def snapshot(state: dict, generated: str, read_draft: DraftReader = read_text,
             github_host: str = DEFAULT_GITHUB_HOST) -> dict:
    """Everything the page needs, as one JSON-ready dict."""
    rows = build_rows(state, read_draft, github_host)
    return {
        "generated": generated,
        "counts": {stage: sum(1 for row in rows if row["stage"] == stage) for stage in STAGES},
        "rows": rows,
        "past": past_reviews(state, {row["key"] for row in rows}, github_host),
        "investigations": investigations(state),
    }


def iso_now() -> str:
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def clock(iso: Optional[str]) -> str:
    """Local wall-clock time of an ISO timestamp."""
    if not iso:
        return "never"
    try:
        moment = datetime.datetime.fromisoformat(iso.replace("Z", "+00:00"))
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
    """The review workflow: the tuios review orchestrator's state file and its drafts."""

    id = "review"
    title = "PR reviews"
    commands = COMMANDS

    def __init__(self, state_path: str, drafts_dir: str, github_host: str):
        self.state_path = state_path
        self.files = {"drafts": drafts_dir}
        self.github_host = github_host

    def load(self) -> dict:
        return load_state(self.state_path)

    def pane(self, state: dict):
        return state.get("pane")

    def command_keys(self, state: dict) -> set:
        """PRs a rereview or skip may name: those with a decision open or a session held."""
        return set(state.get("awaiting", [])) | set(state.get("held", {}))

    def view(self, state: dict) -> dict:
        return layout(snapshot(state, iso_now(), github_host=self.github_host))

    def summary(self, state: dict) -> list:
        return self.view(state)["counts"]
