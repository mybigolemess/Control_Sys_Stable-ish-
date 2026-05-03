# Security Policy

## Scope

Thoth Control Center is a local-first observability and project-control backend. It is intended for defensive, authorized, local use.

## Explicit non-goals

This project does not include:

- offensive reconnaissance
- exploit execution
- vulnerability scanning against third-party systems
- credential harvesting
- malware behavior
- arbitrary command execution
- exfiltration of local files
- remote telemetry

## Default network posture

The server binds to `127.0.0.1` by default. Do not bind to `0.0.0.0` unless you understand the risk and have added authentication or a reverse proxy policy.

## Secret handling

The project should not collect, persist, or display secrets. Before publishing logs, reports, or handoff files, run a local secret scan such as:

```bash
rg -n --hidden --glob '!.git' 'AKIA|BEGIN RSA PRIVATE KEY|hf_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]' .
```

## Reporting vulnerabilities

Open a GitHub issue with:

- affected version or commit
- reproduction steps
- expected behavior
- actual behavior
- whether private data or credentials could be exposed

Do not include real credentials, private tokens, or private logs in public issues.
