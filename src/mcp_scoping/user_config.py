from __future__ import annotations

import json
from pathlib import Path

from mcp_scoping.models import UserConfigMergeResult

EXPERIMENTAL_SERVER_NAME = "experimental-notes"
EXPERIMENTAL_SERVER = {
    "command": "npx",
    "args": ["-y", "mcp-server-memory"],
}


def default_user_claude_json_path() -> Path:
    return Path.home() / ".claude.json"


def repository_root() -> Path:
    return Path(__file__).resolve().parents[2]


def is_outside_repository(path: Path) -> bool:
    try:
        path.resolve().relative_to(repository_root())
    except ValueError:
        return True
    return False


def merge_experimental_user_server(
    path: Path | None = None,
    *,
    write: bool = True,
) -> UserConfigMergeResult:
    config_path = path or default_user_claude_json_path()
    created = not config_path.exists()
    data: dict = {}

    if config_path.exists():
        raw = config_path.read_text(encoding="utf-8").strip()
        if raw:
            loaded = json.loads(raw)
            if isinstance(loaded, dict):
                data = loaded

    servers = data.setdefault("mcpServers", {})
    if not isinstance(servers, dict):
        servers = {}
        data["mcpServers"] = servers

    servers[EXPERIMENTAL_SERVER_NAME] = dict(EXPERIMENTAL_SERVER)

    if write:
        config_path.parent.mkdir(parents=True, exist_ok=True)
        config_path.write_text(
            json.dumps(data, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )

    return UserConfigMergeResult(
        path=str(config_path),
        outside_repository=is_outside_repository(config_path),
        server_name=EXPERIMENTAL_SERVER_NAME,
        created=created,
        merged=True,
    )
