#!/usr/bin/env python3
"""Local workflow dashboard. Serves on 127.0.0.1 only."""
from __future__ import annotations

import json
import os
import sqlite3
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Optional
from urllib.parse import unquote, urlparse

import commands
from workflows.review import DEFAULT_GITHUB_HOST, Review, iso_now

HOST = "127.0.0.1"
DEFAULT_PORT = 8787
FILE_SUFFIX = ".md"
MAX_BODY_BYTES = 1024

DASHBOARD_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(DASHBOARD_DIR, "static")
PAGE = "page.html"
ASSETS = {"/static/app.js": "app.js", "/static/style.css": "style.css"}
CONTENT_TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
                 ".css": "text/css; charset=utf-8"}
SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; "
                               "base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
}

ENV_PATH = os.path.join(DASHBOARD_DIR, ".env")
STATE_DIR = os.path.join(os.path.dirname(DASHBOARD_DIR), "state")


def load_env(path: str) -> dict:
    """KEY=VALUE lines from a gitignored .env, or {} when there is none."""
    try:
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().splitlines()
    except FileNotFoundError:
        return {}
    pairs = (line.split("=", 1) for line in lines if "=" in line and not line.lstrip().startswith("#"))
    return {key.strip(): value.strip() for key, value in pairs}


def setting(name: str, default: str) -> str:
    return os.path.expanduser(os.environ.get(name, default))


def host_allowed(host: Optional[str], port: int) -> bool:
    """Only the dashboard's own address, so a rebound DNS name gets nothing."""
    return host in (f"127.0.0.1:{port}", f"localhost:{port}")


def safe_file_path(root_dir: str, name: str) -> Optional[str]:
    """The path of a markdown file by bare name, or None when the name reaches outside root_dir."""
    if not name or name != os.path.basename(name) or not name.endswith(FILE_SUFFIX):
        return None
    root = os.path.realpath(root_dir)
    path = os.path.realpath(os.path.join(root, name))
    if os.path.dirname(path) != root or not os.path.isfile(path):
        return None
    return path


def read_state(workflow) -> tuple[Optional[dict], Optional[str]]:
    """A workflow's state, or None and why it could not be read."""
    try:
        return workflow.load(), None
    except (OSError, ValueError, sqlite3.Error) as error:
        return None, f"cannot read state: {error}"


class Handler(BaseHTTPRequestHandler):
    server_version = "overlord-dashboard"

    def log_message(self, format, *args):  # noqa: A002 - signature fixed by the base class
        sys.stderr.write("%s %s\n" % (self.log_date_time_string(), format % args))

    def send_body(self, status: int, content_type: str, body: bytes):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        for name, value in SECURITY_HEADERS.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, status: int, data: dict):
        self.send_body(status, "application/json", json.dumps(data).encode("utf-8"))

    def send_text(self, status: int, text: str):
        self.send_body(status, "text/plain; charset=utf-8", text.encode("utf-8"))

    def send_static(self, name: str):
        with open(os.path.join(STATIC_DIR, name), "rb") as handle:
            self.send_body(HTTPStatus.OK, CONTENT_TYPES[os.path.splitext(name)[1]], handle.read())

    def do_GET(self):  # noqa: N802 - name fixed by the base class
        if not host_allowed(self.headers.get("Host"), self.server.server_address[1]):
            self.send_text(HTTPStatus.FORBIDDEN, "local use only")
            return
        url = urlparse(self.path)
        parts = [unquote(part) for part in url.path.strip("/").split("/")] if url.path != "/" else []
        workflows = self.server.workflows
        if not parts or (len(parts) == 2 and parts[0] == "w" and parts[1] in workflows and url.path.endswith("/")):
            self.send_static(PAGE)
        elif url.path in ASSETS:
            self.send_static(ASSETS[url.path])
        elif parts[0] == "api":
            if parts == ["api", "overview"]:
                self.serve_overview()
            elif len(parts) >= 4 and parts[1] == "w" and parts[2] in workflows:
                self.serve_workflow(workflows[parts[2]], parts[3:])
            else:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
        else:
            self.send_text(HTTPStatus.NOT_FOUND, "not found")

    def serve_overview(self):
        cards = []
        for workflow in self.server.workflows.values():
            state, error = read_state(workflow)
            cards.append({"id": workflow.id, "title": workflow.title, "error": error,
                          "counts": workflow.summary(state) if state is not None else []})
        self.send_json(HTTPStatus.OK, {"generated": iso_now(), "workflows": cards})

    def serve_workflow(self, workflow, rest: list):
        if rest == ["state"]:
            state, error = read_state(workflow)
            if state is None:
                self.send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"error": error})
                return
            view = workflow.view(state)
            view["sections"].append(self.sent_section(workflow, state))
            self.send_json(HTTPStatus.OK, {"title": workflow.title, "version": workflow.version(),
                                           "target": commands.pane_session(workflow.pane(state)), **view})
        elif rest == ["version"]:
            try:
                self.send_json(HTTPStatus.OK, {"version": workflow.version()})
            except (OSError, sqlite3.Error) as error:
                self.send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"error": f"cannot read state: {error}"})
        elif len(rest) == 3 and rest[0] == "files" and rest[1] in workflow.files:
            path = safe_file_path(workflow.files[rest[1]], rest[2])
            if path is None:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "no such file"})
                return
            with open(path, "rb") as handle:
                self.send_body(HTTPStatus.OK, "text/plain; charset=utf-8", handle.read())
        else:
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})

    def sent_section(self, workflow, state: dict) -> dict:
        sent = self.server.log.recent(workflow.id)
        states = commands.queue_states(workflow.pane(state)) if sent else None
        return {"title": f"Command history ({len(sent)})", "collapsed": True, "columns": ["at", "command", "status"], "rows": [{"cells": [
            {"text": entry["at"][11:19], "style": "muted"},
            {"text": entry["text"], "style": "code"},
            commands.status(entry, states, workflow.outcome(entry["key"], entry["at"]) if entry.get("key") else None),
        ]} for entry in sent]}

    def do_POST(self):  # noqa: N802 - name fixed by the base class
        port = self.server.server_address[1]
        if not host_allowed(self.headers.get("Host"), port) or not commands.origin_ok(
                self.headers.get("Origin"), self.headers.get("Sec-Fetch-Site"), port):
            self.send_json(HTTPStatus.FORBIDDEN, {"error": "local use only"})
            return
        parts = urlparse(self.path).path.strip("/").split("/")
        workflow = self.server.workflows.get(parts[2]) if len(parts) == 4 and parts[:2] == ["api", "w"] else None
        if workflow is None or parts[3] != "commands":
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
            return
        length = int(self.headers.get("Content-Length") or 0) if (self.headers.get("Content-Length") or "0").isdigit() else 0
        if not (self.headers.get("Content-Type") or "").startswith("application/json") or not 0 < length <= MAX_BODY_BYTES:
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "expected a small JSON body"})
            return
        try:
            body = json.loads(self.rfile.read(length))
        except ValueError:
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "expected a small JSON body"})
            return
        state, error = read_state(workflow)
        if state is None:
            self.send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"error": error})
            return
        pane = workflow.pane(state)
        entry = {"at": iso_now(), "workflow": workflow.id, "text": None, "pane": pane,
                 "key": body.get("key") if isinstance(body, dict) else None}
        try:
            entry["text"] = commands.prompt_text(workflow, state, body)
            entry["queue_id"] = commands.send(pane, entry["text"])
        except commands.CommandError as refusal:
            entry["error"] = str(refusal)
            entry["text"] = entry["text"] or str(body.get("command") if isinstance(body, dict) else "?")
            self.server.log.append(entry)
            self.send_json(HTTPStatus.CONFLICT, {"error": entry["error"]})
            return
        self.server.log.append(entry)
        self.send_json(HTTPStatus.OK, {"queued": entry["queue_id"], "text": entry["text"]})


def main():
    for key, value in load_env(ENV_PATH).items():
        os.environ.setdefault(key, value)
    review = Review(
        setting("OVERLORD_DB", os.path.join(STATE_DIR, "overlord.db")),
        setting("REVIEW_DRAFTS", os.path.join(STATE_DIR, "review", "drafts")),
        setting("GITHUB_HOST", DEFAULT_GITHUB_HOST).rstrip("/"),
    )
    port = int(setting("PORT", str(DEFAULT_PORT)))
    server = ThreadingHTTPServer((HOST, port), Handler)
    server.workflows = {review.id: review}
    server.log = commands.CommandLog(setting("DASHBOARD_LOG", os.path.join(STATE_DIR, "dashboard", "commands.jsonl")))
    print(f"dashboard: http://{HOST}:{port}/", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
