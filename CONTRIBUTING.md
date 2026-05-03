# Contributing

## Development setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check .
```

## Design principles

- local-first
- explicit user control
- read-only probes unless a future feature is separately approved
- no secret collection
- no remote telemetry by default
- simple, auditable Python before heavy frameworks
- safe defaults over clever automation

## Pull request checklist

- [ ] Tests pass.
- [ ] No private data, real tokens, or machine-specific paths were committed.
- [ ] New probes are read-only and documented.
- [ ] Network-facing changes preserve loopback-only default behavior.
- [ ] Documentation was updated.
