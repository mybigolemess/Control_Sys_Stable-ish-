from __future__ import annotations

import os
import platform
import shutil
import subprocess
from pathlib import Path
from typing import Any


def machine_snapshot() -> dict[str, Any]:
    """Read-only machine snapshot with no private file content."""

    usage = shutil.disk_usage(Path.home())
    return {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "hostname": platform.node(),
        "cwd": str(Path.cwd()),
        "home_disk": {
            "total_bytes": usage.total,
            "used_bytes": usage.used,
            "free_bytes": usage.free,
        },
    }


def git_snapshot(repo: str | Path = ".") -> dict[str, Any]:
    """Read-only Git status snapshot for an explicitly provided repo path."""

    repo_path = Path(repo).expanduser().resolve()
    if not (repo_path / ".git").exists():
        return {"repo": str(repo_path), "is_git_repo": False}

    branch = _git(repo_path, ["branch", "--show-current"])
    status = _git(repo_path, ["status", "--short"])
    latest_commit = _git(repo_path, ["log", "-1", "--pretty=%h %s"])
    remote = _git(repo_path, ["remote", "-v"])

    return {
        "repo": str(repo_path),
        "is_git_repo": True,
        "branch": branch.strip(),
        "latest_commit": latest_commit.strip(),
        "dirty": bool(status.strip()),
        "status_short": status.splitlines()[:100],
        "remotes": remote.splitlines()[:20],
    }


def service_hint_snapshot() -> dict[str, Any]:
    """Non-invasive hints only. Does not connect to localhost services."""

    return {
        "known_local_ai_ports": {
            "ollama_default": 11434,
            "open_webui_common": 8080,
            "nats_default": 4222,
            "nats_monitoring_common": 8222,
        },
        "note": "This snapshot documents common ports only; it does not scan or connect.",
    }


def _git(repo_path: Path, args: list[str]) -> str:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=repo_path,
            env=env,
            check=False,
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return ""
    if result.returncode != 0:
        return result.stderr.strip()
    return result.stdout.strip()
