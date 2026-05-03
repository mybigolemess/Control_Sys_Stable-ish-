# Architecture

## Components

```text
AI/coder handoffs ─┐
terminal scripts ──┼──> thothctl ──> SQLite event/snapshot store ──> HTTP/SSE API ──> UI
safe probes ───────┘
```

## Storage

SQLite is used because it is:

- local
- easy to inspect
- durable enough for a personal control plane
- simple to back up
- available without running a separate database service

Tables:

- `events`: append-only event stream
- `snapshots`: latest known state by key

## Server

The initial server uses Python standard library `http.server` to minimize dependency risk. A future release may add FastAPI as an optional extra if the API surface grows.

## Safety model

Only read-only probes are included. Any future write-capable action should require:

1. explicit allowlist
2. visible user approval
3. event log entry
4. dry-run mode
5. documented rollback strategy where possible
