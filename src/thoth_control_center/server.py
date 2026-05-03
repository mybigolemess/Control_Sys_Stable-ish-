from __future__ import annotations

import json
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from .store import EventStore


class ThothHandler(BaseHTTPRequestHandler):
    store: EventStore

    def do_GET(self) -> None:  # noqa: N802
        route = urlparse(self.path).path
        if route == "/health":
            self._send_json({"ok": True, "db": str(self.store.db_path)})
            return
        if route == "/events":
            self._send_json({"events": self.store.list_events(limit=100)})
            return
        if route == "/snapshots":
            self._send_json({"snapshots": self.store.list_snapshots()})
            return
        if route == "/stream":
            self._stream()
            return
        self._send_json({"error": "not_found"}, status=HTTPStatus.NOT_FOUND)

    def log_message(self, format: str, *args: object) -> None:
        # Keep server output quiet by default.
        return

    def _send_json(self, payload: dict, status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload, indent=2, sort_keys=True).encode("utf-8")
        self.send_response(status.value)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _stream(self) -> None:
        self.send_response(HTTPStatus.OK.value)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.end_headers()

        last_seen = 0
        for _ in range(3600):
            events = self.store.list_events(limit=10)
            newest = events[0]["id"] if events else 0
            if newest != last_seen:
                payload = json.dumps({"events": events}, sort_keys=True)
                self.wfile.write(f"event: events\ndata: {payload}\n\n".encode("utf-8"))
                self.wfile.flush()
                last_seen = newest
            time.sleep(1)


def serve(db_path: str | Path, host: str = "127.0.0.1", port: int = 8765) -> None:
    store = EventStore(db_path)
    store.init()

    class Handler(ThothHandler):
        pass

    Handler.store = store
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"Thoth Control Center listening on http://{host}:{port}")
    server.serve_forever()
