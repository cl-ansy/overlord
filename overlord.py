#!/usr/bin/env python3
"""Workflow state for overlord's agents: `overlord <workflow> <command> ...`, JSON on stdout."""
from __future__ import annotations

import argparse
import contextlib
import json
import os
import sqlite3
import sys
from datetime import datetime
from typing import Optional

REPO_DIR = os.path.dirname(os.path.realpath(__file__))
STATE_DIR = os.environ.get("OVERLORD_STATE", os.path.join(REPO_DIR, "state"))
DB_NAME = "overlord.db"
EXPORT_NAME = "events.jsonl"
LOCK_TIMEOUT_S = 10

# Append only: index + 1 is the user_version a database reaches after that step.
MIGRATIONS = [
    """
    CREATE TABLE meta (workflow TEXT NOT NULL, key TEXT NOT NULL, value TEXT NOT NULL,
                       PRIMARY KEY (workflow, key));
    CREATE TABLE events (id INTEGER PRIMARY KEY, workflow TEXT NOT NULL, item TEXT, at TEXT NOT NULL,
                         kind TEXT NOT NULL, payload TEXT NOT NULL);
    CREATE INDEX events_item ON events (workflow, item);
    CREATE TABLE review_items (
        key TEXT PRIMARY KEY, stage TEXT NOT NULL, url TEXT, title TEXT, base TEXT, head TEXT,
        verdict TEXT, outcome TEXT, session TEXT, worktree TEXT, draft TEXT, report TEXT, review_url TEXT,
        stacked_on TEXT, started TEXT, posted TEXT, updated TEXT NOT NULL);
    """,
]

REVIEW = "review"
STAGES = ("pending", "running", "awaiting", "held", "done")
EVENTS = ("APPROVE", "COMMENT", "REQUEST_CHANGES")
CLOSE_OUTCOMES = ("merged", "closed")
ITEM_FIELDS = ("url", "title", "base", "head", "verdict", "outcome", "session", "worktree", "draft", "report",
               "review_url", "stacked_on", "started", "posted")
# What a fresh review starts without: everything from the last one but the PR's own facts.
FRESH = {name: None for name in ("verdict", "outcome", "session", "worktree", "draft", "report", "review_url",
                                 "stacked_on", "started", "posted")}


class StateError(Exception):
    """A refused command. The message is written for the agent that sent it."""


def now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def connect(state_dir: str = STATE_DIR) -> sqlite3.Connection:
    os.makedirs(state_dir, exist_ok=True)
    db = sqlite3.connect(os.path.join(state_dir, DB_NAME), timeout=LOCK_TIMEOUT_S, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    migrate(db)
    return db


def migrate(db: sqlite3.Connection) -> None:
    version = db.execute("PRAGMA user_version").fetchone()[0]
    for index, script in enumerate(MIGRATIONS[version:], start=version + 1):
        db.execute("BEGIN IMMEDIATE")
        try:
            for statement in filter(str.strip, script.split(";")):
                db.execute(statement)
            db.execute(f"PRAGMA user_version = {index}")
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise


class Store:
    """One workflow's view of the database. Every write records an event and exports it."""

    def __init__(self, db: sqlite3.Connection, workflow: str, state_dir: str = STATE_DIR):
        self.db = db
        self.workflow = workflow
        self.export_path = os.path.join(state_dir, workflow, EXPORT_NAME)

    def write(self, item: Optional[str], kind: str, payload: dict, change) -> dict:
        """Run `change(db)` and log the event in one transaction, then append the event to the export."""
        event = {"workflow": self.workflow, "item": item, "at": now(), "kind": kind, "payload": payload}
        self.db.execute("BEGIN IMMEDIATE")
        try:
            result = change(self.db)
            self.db.execute("INSERT INTO events (workflow, item, at, kind, payload) VALUES (?, ?, ?, ?, ?)",
                            (self.workflow, item, event["at"], kind, json.dumps(payload)))
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            raise
        os.makedirs(os.path.dirname(self.export_path), exist_ok=True)
        with open(self.export_path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(event) + "\n")
        return result

    def meta(self) -> dict:
        rows = self.db.execute("SELECT key, value FROM meta WHERE workflow = ?", (self.workflow,))
        return {row["key"]: json.loads(row["value"]) for row in rows}

    def set_meta(self, key: str, value) -> dict:
        def change(db):
            db.execute("INSERT OR REPLACE INTO meta (workflow, key, value) VALUES (?, ?, ?)",
                       (self.workflow, key, json.dumps(value)))
            return {key: value}
        return self.write(None, "meta", {key: value}, change)

    def events(self, item: str, limit: int) -> list:
        rows = self.db.execute("SELECT at, kind, payload FROM events WHERE workflow = ? AND item = ? "
                               "ORDER BY id DESC LIMIT ?", (self.workflow, item, limit))
        return [{"at": row["at"], "kind": row["kind"], **json.loads(row["payload"])} for row in rows]


# Review: which stages each command may start from, and where it leaves the item.
TRANSITIONS = {
    "enqueue": (("done", None), "pending"),
    "start": (("pending",), "running"),
    "collect": (("running",), "awaiting"),
    "post": (("awaiting",), "held"),
    "skip": (("pending", "awaiting", "held"), "done"),
    "close": (("awaiting", "held"), "done"),
    "fail": (("running",), "done"),
}


class Review:
    def __init__(self, store: Store):
        self.store = store

    def item(self, key: str) -> Optional[dict]:
        row = self.store.db.execute("SELECT * FROM review_items WHERE key = ?", (key,)).fetchone()
        return dict(row) if row else None

    def require(self, key: str) -> dict:
        item = self.item(key)
        if item is None:
            raise StateError(f"{key} is not tracked; `enqueue {key} <url>` adds it")
        return item

    def move(self, command: str, key: str, fields: dict, payload: Optional[dict] = None) -> dict:
        allowed, target = TRANSITIONS[command]
        item = self.item(key)
        stage = item["stage"] if item else None
        if stage not in allowed:
            starts = " or ".join(s if s else "untracked" for s in allowed)
            raise StateError(f"{command} needs {key} {starts}; it is {stage or 'untracked'}")
        return self.apply(command, key, target, fields, payload)

    def apply(self, kind: str, key: str, stage: str, fields: dict, payload: Optional[dict] = None) -> dict:
        values = {"stage": stage, **{name: fields[name] for name in ITEM_FIELDS if name in fields}, "updated": now()}

        def change(db):
            db.execute("INSERT INTO review_items (key, stage, updated) VALUES (?, ?, ?) ON CONFLICT(key) DO NOTHING",
                       (key, stage, values["updated"]))
            db.execute(f"UPDATE review_items SET {', '.join(f'{name} = ?' for name in values)} WHERE key = ?",
                       (*values.values(), key))
            return self.item(key)
        return self.store.write(key, kind, payload if payload is not None else {k: v for k, v in values.items()
                                                                                   if k != "updated"}, change)

    def enqueue(self, key: str, url: str) -> dict:
        return self.move("enqueue", key, {**FRESH, "url": url})

    def start(self, key: str, **fields) -> dict:
        return self.move("start", key, {**fields, "started": now()})

    def collect(self, key: str, verdict: str, stacked_on: Optional[str]) -> dict:
        return self.move("collect", key, {"verdict": check_event(verdict), "stacked_on": stacked_on})

    def post(self, key: str, event: str, review_url: Optional[str]) -> dict:
        return self.move("post", key, {"verdict": check_event(event), "review_url": review_url, "posted": now()})

    def skip(self, key: str) -> dict:
        return self.move("skip", key, {"outcome": "skipped"})

    def close(self, key: str, outcome: str) -> dict:
        if outcome not in CLOSE_OUTCOMES:
            raise StateError(f"close takes one of {', '.join(CLOSE_OUTCOMES)}, not {outcome!r}")
        return self.move("close", key, {"outcome": outcome})

    def fail(self, key: str, reason: str) -> dict:
        return self.move("fail", key, {"outcome": "failed"}, {"outcome": "failed", "reason": reason})

    def rereview(self, key: str, head: Optional[str], draft: Optional[str], report: Optional[str]) -> dict:
        """Held with a live pane and a new head: continue in that pane. Anything else: back to pending."""
        stage = self.require(key)["stage"]
        if stage == "held" and head:
            if not (draft and report):
                raise StateError("rereview of a held pane needs --head, --draft and --report")
            return self.apply("rereview", key, "running", {"head": head, "draft": draft, "report": report,
                                                           "verdict": None, "started": now()})
        if stage == "pending":
            raise StateError(f"rereview needs {key} running, awaiting, held or done; it is pending")
        return self.apply("rereview", key, "pending", FRESH)

    def release(self, key: str, session: bool, worktree: bool) -> dict:
        """Its session was killed, its checkout removed, or both when neither is named."""
        item = self.require(key)
        gone = [name for name, named in (("session", session), ("worktree", worktree)) if named or not (session or worktree)]
        return self.apply("release", key, item["stage"], {name: None for name in gone})

    def note(self, key: str, text: str) -> dict:
        self.require(key)
        return self.store.write(key, "note", {"text": text}, lambda db: self.item(key))

    def get(self, key: str, events: int) -> dict:
        return {**self.require(key), "events": self.store.events(key, events)}

    def show(self, include_done: bool) -> dict:
        stages = STAGES if include_done else STAGES[:-1]
        rows = self.store.db.execute(
            f"SELECT * FROM review_items WHERE stage IN ({', '.join('?' * len(stages))}) ORDER BY updated",
            stages)
        items = {stage: [] for stage in stages}
        for row in rows:
            items[row["stage"]].append({k: v for k, v in dict(row).items() if v is not None and k != "stage"})
        return {"meta": self.store.meta(), **items}


def check_event(event: str) -> str:
    if event not in EVENTS:
        raise StateError(f"event is one of {', '.join(EVENTS)}, not {event!r}")
    return event


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="overlord", description=__doc__)
    workflows = root.add_subparsers(dest="workflow", required=True)
    review = workflows.add_parser(REVIEW, help="PR reviews").add_subparsers(dest="command", required=True)

    review.add_parser("enqueue", help="track a PR as pending").add_argument("key")
    review.choices["enqueue"].add_argument("url")
    start = review.add_parser("start", help="pending -> running")
    start.add_argument("key")
    for name in ("head", "base", "title", "session", "draft", "report"):
        start.add_argument(f"--{name}", required=True)
    start.add_argument("--worktree")
    collect = review.add_parser("collect", help="running -> awaiting")
    collect.add_argument("key")
    collect.add_argument("--verdict", required=True)
    collect.add_argument("--stacked-on")
    post = review.add_parser("post", help="awaiting -> held")
    post.add_argument("key")
    post.add_argument("event")
    post.add_argument("--review-url")
    review.add_parser("skip", help="pending, awaiting or held -> done").add_argument("key")
    close = review.add_parser("close", help="awaiting or held -> done, when the PR merges or closes")
    close.add_argument("key")
    close.add_argument("outcome")
    fail = review.add_parser("fail", help="running -> done, when a reviewer wrote no draft")
    fail.add_argument("key")
    fail.add_argument("reason")
    rereview = review.add_parser("rereview", help="back to pending, or held -> running in the same pane with --head")
    rereview.add_argument("key")
    for name in ("head", "draft", "report"):
        rereview.add_argument(f"--{name}")
    release = review.add_parser("release", help="its session or checkout is gone (both unless one is named)")
    release.add_argument("key")
    release.add_argument("--session", action="store_true")
    release.add_argument("--worktree", action="store_true")
    note = review.add_parser("note", help="record anything the commands don't cover")
    note.add_argument("key")
    note.add_argument("text")
    get = review.add_parser("get", help="one PR with its recent events")
    get.add_argument("key")
    get.add_argument("--events", type=int, default=10)
    review.add_parser("show", help="current state").add_argument("--all", action="store_true")
    pane = review.add_parser("pane", help="record the orchestrator's own tuios pane")
    for name in ("session", "window-id", "agent-session-id"):
        pane.add_argument(f"--{name}", required=True)
    meta = review.add_parser("meta", help="set a workflow setting such as gh_login")
    meta.add_argument("key")
    meta.add_argument("value")
    return root


def run(args: argparse.Namespace, review: Review) -> dict:
    command = args.command
    if command == "enqueue":
        return review.enqueue(args.key, args.url)
    if command == "start":
        return review.start(args.key, head=args.head, base=args.base, title=args.title, session=args.session,
                            worktree=args.worktree, draft=args.draft, report=args.report)
    if command == "collect":
        return review.collect(args.key, args.verdict, args.stacked_on)
    if command == "post":
        return review.post(args.key, args.event, args.review_url)
    if command == "skip":
        return review.skip(args.key)
    if command == "close":
        return review.close(args.key, args.outcome)
    if command == "fail":
        return review.fail(args.key, args.reason)
    if command == "rereview":
        return review.rereview(args.key, args.head, args.draft, args.report)
    if command == "release":
        return review.release(args.key, args.session, args.worktree)
    if command == "note":
        return review.note(args.key, args.text)
    if command == "get":
        return review.get(args.key, args.events)
    if command == "show":
        return review.show(args.all)
    if command == "pane":
        return review.store.set_meta("pane", {"session": args.session, "window_id": args.window_id,
                                              "agent_session_id": args.agent_session_id})
    return review.store.set_meta(args.key, args.value)


def main(argv: Optional[list] = None) -> int:
    args = parser().parse_args(argv)
    try:
        with contextlib.closing(connect(STATE_DIR)) as db:
            result = run(args, Review(Store(db, args.workflow, STATE_DIR)))
    except StateError as error:
        print(f"overlord: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
