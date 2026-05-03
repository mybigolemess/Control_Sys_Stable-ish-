from __future__ import annotations

import argparse
import json
from pathlib import Path

from .ingest import ingest_handoff
from .probes import git_snapshot, machine_snapshot, service_hint_snapshot
from .server import serve
from .store import DEFAULT_DB, EventStore


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="thothctl")
    parser.add_argument("--db", default=str(DEFAULT_DB), help="SQLite database path")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init-db", help="Initialize the SQLite database")

    event = sub.add_parser("event", help="Append an event")
    event.add_argument("--type", default="note")
    event.add_argument("--source", default="manual")
    event.add_argument("--message", required=True)
    event.add_argument("--payload-json", default="{}")

    snap = sub.add_parser("snapshot", help="Capture safe local snapshots")
    snap.add_argument("--repo", default=".")

    ingest = sub.add_parser("ingest", help="Ingest a handoff text/markdown file")
    ingest.add_argument("path")

    demo = sub.add_parser("demo", help="Create demo events and snapshots")
    demo.add_argument("--repo", default=".")

    server = sub.add_parser("serve", help="Run local HTTP/SSE server")
    server.add_argument("--host", default="127.0.0.1")
    server.add_argument("--port", type=int, default=8765)

    sub.add_parser("events", help="Print recent events as JSON")
    sub.add_parser("snapshots", help="Print snapshots as JSON")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    store = EventStore(Path(args.db))

    if args.command == "init-db":
        store.init()
        print(f"initialized {store.db_path}")
        return 0

    if args.command == "event":
        payload = json.loads(args.payload_json)
        event_id = store.add_event(args.type, args.source, args.message, payload)
        print(json.dumps({"event_id": event_id}, indent=2))
        return 0

    if args.command == "snapshot":
        _write_snapshots(store, args.repo)
        print(json.dumps({"ok": True, "snapshots": store.list_snapshots()}, indent=2))
        return 0

    if args.command == "ingest":
        event_id = ingest_handoff(args.path, store)
        print(json.dumps({"event_id": event_id}, indent=2))
        return 0

    if args.command == "demo":
        store.add_event("project.started", "demo", "Created Thoth Control Center demo event")
        _write_snapshots(store, args.repo)
        print(json.dumps({"ok": True, "events": store.list_events()}, indent=2))
        return 0

    if args.command == "serve":
        serve(store.db_path, args.host, args.port)
        return 0

    if args.command == "events":
        print(json.dumps({"events": store.list_events()}, indent=2))
        return 0

    if args.command == "snapshots":
        print(json.dumps({"snapshots": store.list_snapshots()}, indent=2))
        return 0

    raise AssertionError(f"Unhandled command: {args.command}")


def _write_snapshots(store: EventStore, repo: str) -> None:
    store.upsert_snapshot("machine", "safe-probe", machine_snapshot())
    store.upsert_snapshot("git", "safe-probe", git_snapshot(repo))
    store.upsert_snapshot("service_hints", "safe-probe", service_hint_snapshot())
    store.add_event("snapshot.captured", "safe-probe", "Captured safe local snapshots")


if __name__ == "__main__":
    raise SystemExit(main())
