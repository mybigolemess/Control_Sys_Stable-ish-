from __future__ import annotations

from pathlib import Path

from .store import EventStore


def ingest_handoff(path: str | Path, store: EventStore) -> int:
    """Ingest a markdown/text handoff without interpreting it as executable code."""

    handoff_path = Path(path).expanduser().resolve()
    if not handoff_path.exists():
        raise FileNotFoundError(handoff_path)

    text = handoff_path.read_text(encoding="utf-8", errors="replace")
    preview = text[:500]
    return store.add_event(
        event_type="handoff.ingested",
        source="file-drop",
        message=f"Ingested handoff: {handoff_path.name}",
        payload={
            "path": str(handoff_path),
            "bytes": handoff_path.stat().st_size,
            "preview": preview,
        },
    )
