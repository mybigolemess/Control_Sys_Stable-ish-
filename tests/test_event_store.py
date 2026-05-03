from thoth_control_center.store import EventStore


def test_event_roundtrip(tmp_path):
    store = EventStore(tmp_path / "test.db")
    event_id = store.add_event("note", "pytest", "hello", {"x": 1})
    rows = store.list_events()

    assert event_id == 1
    assert rows[0]["event_type"] == "note"
    assert rows[0]["source"] == "pytest"
    assert rows[0]["message"] == "hello"
    assert rows[0]["payload"] == {"x": 1}


def test_snapshot_upsert(tmp_path):
    store = EventStore(tmp_path / "test.db")
    store.upsert_snapshot("machine", "pytest", {"a": 1})
    store.upsert_snapshot("machine", "pytest", {"a": 2})

    snapshots = store.list_snapshots()
    assert len(snapshots) == 1
    assert snapshots[0]["key"] == "machine"
    assert snapshots[0]["payload"] == {"a": 2}
