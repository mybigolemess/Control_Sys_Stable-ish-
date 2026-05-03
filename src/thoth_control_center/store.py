from __future__ import annotations

import json
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any


DEFAULT_DB = Path.home() / ".local/share/thoth-control-center/thoth.db"


@dataclass(frozen=True)
class Event:
    event_type: str
    source: str
    message: str
    payload: dict[str, Any]


class EventStore:
    """SQLite-backed append-only event and snapshot store."""

    def __init__(self, db_path: str | Path = DEFAULT_DB) -> None:
        self.db_path = Path(db_path).expanduser()

    def connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at REAL NOT NULL,
                    event_type TEXT NOT NULL,
                    source TEXT NOT NULL,
                    message TEXT NOT NULL,
                    payload_json TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS snapshots (
                    key TEXT PRIMARY KEY,
                    updated_at REAL NOT NULL,
                    source TEXT NOT NULL,
                    payload_json TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_events_created_at
                ON events(created_at DESC);

                CREATE INDEX IF NOT EXISTS idx_events_type
                ON events(event_type);
                """
            )

    def add_event(
        self,
        event_type: str,
        source: str,
        message: str,
        payload: dict[str, Any] | None = None,
    ) -> int:
        self.init()
        payload = payload or {}
        with self.connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO events (created_at, event_type, source, message, payload_json)
                VALUES (?, ?, ?, ?, ?)
                """,
                (time.time(), event_type, source, message, json.dumps(payload, sort_keys=True)),
            )
            return int(cursor.lastrowid)

    def list_events(self, limit: int = 50) -> list[dict[str, Any]]:
        self.init()
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT id, created_at, event_type, source, message, payload_json
                FROM events
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [self._event_row_to_dict(row) for row in rows]

    def upsert_snapshot(self, key: str, source: str, payload: dict[str, Any]) -> None:
        self.init()
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO snapshots (key, updated_at, source, payload_json)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET
                    updated_at = excluded.updated_at,
                    source = excluded.source,
                    payload_json = excluded.payload_json
                """,
                (key, time.time(), source, json.dumps(payload, sort_keys=True)),
            )

    def list_snapshots(self) -> list[dict[str, Any]]:
        self.init()
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT key, updated_at, source, payload_json
                FROM snapshots
                ORDER BY key ASC
                """
            ).fetchall()
        return [self._snapshot_row_to_dict(row) for row in rows]

    @staticmethod
    def _event_row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": row["id"],
            "created_at": row["created_at"],
            "event_type": row["event_type"],
            "source": row["source"],
            "message": row["message"],
            "payload": json.loads(row["payload_json"]),
        }

    @staticmethod
    def _snapshot_row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "key": row["key"],
            "updated_at": row["updated_at"],
            "source": row["source"],
            "payload": json.loads(row["payload_json"]),
        }
