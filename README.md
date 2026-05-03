# Thoth Control Center

**Local-first control plane for AI-assisted development, security-safe automation, and project observability.**

Thoth Control Center is a small, auditable backend for developers who use AI coding agents, local LLMs, terminals, and project logs across multiple tools. It gives those systems a shared local event stream, SQLite snapshot store, file-drop inbox, and safe system probes without requiring a cloud account.

The initial release is intentionally conservative: it tracks local project state, handoffs, build notes, and safe machine snapshots. It does **not** run offensive security scans, execute arbitrary commands, collect secrets, or send telemetry to third parties.

## Why this exists

AI-assisted development is becoming multi-agent and fragmented:

- terminal sessions create logs
- AI coding tools generate handoffs
- local LLMs run in separate services
- repositories drift from written plans
- project status gets buried in chat transcripts

Thoth Control Center gives maintainers a simple local substrate for this work:

1. **Event store** — append-only SQLite event log.
2. **Snapshot store** — current machine/repo/service state.
3. **Handoff inbox** — file-drop interface for AI models, coders, and scripts.
4. **Safe probes** — allowlisted read-only system checks.
5. **HTTP/SSE backend** — local UI or dashboard can subscribe to live updates.

## Current status

This repo is a public, cleaned, open-source extraction of a larger personal tooling ecosystem. It is designed to be useful to other maintainers without exposing private data, credentials, or unsafe automation.

Implemented in this initial public release:

- SQLite-backed event and snapshot storage
- CLI for database initialization, event ingestion, and demo snapshots
- Local loopback HTTP API
- Server-Sent Events endpoint for live UI refresh
- Read-only safe probes for machine/repo status
- File-drop handoff ingestion
- Tests for core event-store behavior
- Documentation for architecture, roadmap, and security boundaries

## Install

Requires Python 3.11+.

```bash
git clone https://github.com/YOUR_USERNAME/thoth-control-center.git
cd thoth-control-center
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## Quick start

```bash
thothctl init-db
thothctl demo
thothctl snapshot --repo .
thothctl serve --host 127.0.0.1 --port 8765
```

Then open:

```text
http://127.0.0.1:8765/health
http://127.0.0.1:8765/events
http://127.0.0.1:8765/snapshots
```

SSE endpoint:

```text
http://127.0.0.1:8765/stream
```

## CLI

```bash
thothctl --help
thothctl init-db --db ~/.local/share/thoth-control-center/thoth.db
thothctl event --type note --source manual --message "Started Native Control Center build"
thothctl snapshot --repo .
thothctl ingest examples/sample_handoff.md
thothctl serve
```

## API

| Endpoint | Method | Purpose |
|---|---:|---|
| `/health` | GET | Basic process and database health |
| `/events` | GET | Recent events |
| `/snapshots` | GET | Latest snapshots by key |
| `/stream` | GET | Server-Sent Events stream |

The API binds to `127.0.0.1` by default. Keep it loopback-only unless you have intentionally placed it behind authentication.

## Security boundaries

This project is intentionally defensive and local-first.

It **does not**:

- execute arbitrary shell commands
- perform port scans
- perform external reconnaissance
- scrape private data
- upload telemetry
- store secrets intentionally
- bypass access controls

Safe probes are read-only and allowlisted. See [`SECURITY.md`](SECURITY.md).

## Intended users

- open-source maintainers using AI coding agents
- solo developers managing many repos and handoffs
- local-first AI/LLM builders
- security-conscious developers who want audit trails without SaaS telemetry
- people building desktop dashboards around local dev systems

## Roadmap

See [`docs/ROADMAP.md`](docs/ROADMAP.md).

Near-term:

- PySide6 desktop dashboard
- NATS bridge for local event bus integration
- GitHub Actions status importer
- structured AI-agent handoff schema
- richer repo health probes
- signed event export/import
- plugin interface for local-only integrations

## Project summary for grants / access programs

See [`docs/PROGRAM_APPLICATION_SUMMARY.md`](docs/PROGRAM_APPLICATION_SUMMARY.md).

## License

MIT. See [`LICENSE`](LICENSE).
