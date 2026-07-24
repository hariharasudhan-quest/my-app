"""Dependency-free Notes CRUD API using the Python standard library.

Run:  python3 app.py [port]   (default port 8000)
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

NOTE_RE = re.compile(r"^/notes/(\d+)/?$")


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class NoteStore:
    """In-memory note store with incremental integer ids."""

    def __init__(self) -> None:
        self._notes: dict[int, dict[str, Any]] = {}
        self._next_id = 1

    def create(self, title: str, content: str) -> dict[str, Any]:
        note_id = self._next_id
        self._next_id += 1
        ts = _now()
        note = {
            "id": note_id,
            "title": title,
            "content": content,
            "created_at": ts,
            "updated_at": ts,
        }
        self._notes[note_id] = note
        return dict(note)

    def list(self) -> list[dict[str, Any]]:
        return [dict(n) for n in self._notes.values()]

    def get(self, note_id: int) -> dict[str, Any] | None:
        note = self._notes.get(note_id)
        return dict(note) if note else None

    def update(
        self, note_id: int, title: str | None, content: str | None
    ) -> dict[str, Any] | None:
        note = self._notes.get(note_id)
        if note is None:
            return None
        if title is not None:
            note["title"] = title
        if content is not None:
            note["content"] = content
        note["updated_at"] = _now()
        return dict(note)

    def delete(self, note_id: int) -> bool:
        return self._notes.pop(note_id, None) is not None


class NotesHandler(BaseHTTPRequestHandler):
    store = NoteStore()

    # --- helpers -----------------------------------------------------------
    def _send(self, status: int, payload: Any) -> None:
        if payload is None:
            self.send_response(status)
            self.end_headers()
            return
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _error(self, status: int, message: str) -> None:
        self._send(status, {"error": message})

    def _read_json(self) -> dict[str, Any] | None:
        length = int(self.headers.get("Content-Length", 0) or 0)
        if length == 0:
            return None
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return None
        if not isinstance(data, dict):
            return None
        return data

    def _note_fields(self, body: dict[str, Any] | None) -> tuple[str | None, str | None, str | None]:
        if body is None:
            return None, None, "request body must be valid JSON"
        title = body.get("title")
        content = body.get("content")
        if not isinstance(title, str) or not title.strip():
            return None, None, "title is required and must be a non-empty string"
        if not isinstance(content, str):
            return None, None, "content must be a string"
        return title, content, None

    # --- routes ------------------------------------------------------------
    def do_GET(self) -> None:  # noqa: N802
        path = self.path.split("?", 1)[0]
        if path == "/notes" or path == "/notes/":
            self._send(200, self.store.list())
            return
        match = NOTE_RE.match(path)
        if match:
            note = self.store.get(int(match.group(1)))
            if note is None:
                self._error(404, "note not found")
                return
            self._send(200, note)
            return
        self._error(404, "not found")

    def do_POST(self) -> None:  # noqa: N802
        path = self.path.split("?", 1)[0]
        if path != "/notes" and path != "/notes/":
            self._error(404, "not found")
            return
        body = self._read_json()
        title, content, err = self._note_fields(body)
        if err:
            self._error(400, err)
            return
        self._send(201, self.store.create(title, content))

    def do_PUT(self) -> None:  # noqa: N802
        path = self.path.split("?", 1)[0]
        match = NOTE_RE.match(path)
        if not match:
            self._error(404, "not found")
            return
        note_id = int(match.group(1))
        if self.store.get(note_id) is None:
            self._error(404, "note not found")
            return
        body = self._read_json()
        if body is None:
            self._error(400, "request body must be valid JSON")
            return
        if not isinstance(body, dict):
            self._error(400, "request body must be a JSON object")
            return
        title = body.get("title")
        content = body.get("content")
        if title is not None and (not isinstance(title, str) or not title.strip()):
            self._error(400, "title must be a non-empty string")
            return
        if content is not None and not isinstance(content, str):
            self._error(400, "content must be a string")
            return
        updated = self.store.update(note_id, title, content)
        self._send(200, updated)

    def do_DELETE(self) -> None:  # noqa: N802
        path = self.path.split("?", 1)[0]
        match = NOTE_RE.match(path)
        if not match:
            self._error(404, "not found")
            return
        note_id = int(match.group(1))
        if not self.store.delete(note_id):
            self._error(404, "note not found")
            return
        self._send(204, None)

    def log_message(self, *args: Any) -> None:  # silence default logging
        return


def build_server(port: int = 8000) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("0.0.0.0", port), NotesHandler)


def main() -> None:
    import sys

    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    server = build_server(port)
    print(f"Notes CRUD API listening on http://0.0.0.0:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()


if __name__ == "__main__":
    main()