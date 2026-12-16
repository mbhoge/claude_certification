from __future__ import annotations

import json
import re
from pathlib import Path

from mcp_scoping.models import McpServerConfig, ProjectConfigValidation

GITHUB_TOKEN_REF = "${GITHUB_TOKEN}"
SECRET_PATTERNS = (
    re.compile(r"github_pat_[A-Za-z0-9_]+"),
    re.compile(r"ghp_[A-Za-z0-9]+"),
    re.compile(r"Bearer\s+(?!\$\{GITHUB_TOKEN\})[A-Za-z0-9._\-]+"),
)


def default_project_mcp_path() -> Path:
    return Path(__file__).resolve().parents[2] / ".mcp.json"


def load_project_mcp_json(path: Path | None = None) -> dict:
    config_path = path or default_project_mcp_path()
    return json.loads(config_path.read_text(encoding="utf-8"))


def parse_project_servers(path: Path | None = None) -> tuple[McpServerConfig, ...]:
    raw = load_project_mcp_json(path)
    servers = raw.get("mcpServers", {})
    parsed: list[McpServerConfig] = []
    for name, entry in servers.items():
        transport = entry.get("type", "stdio")
        parsed.append(
            McpServerConfig(
                name=name,
                scope="project",
                transport=transport,
                url=entry.get("url"),
                command=entry.get("command"),
                args=tuple(entry.get("args") or ()),
                headers=dict(entry.get("headers") or {}),
            )
        )
    return tuple(parsed)


def validate_project_mcp_json(path: Path | None = None) -> ProjectConfigValidation:
    config_path = path or default_project_mcp_path()
    errors: list[str] = []

    if not config_path.exists():
        return ProjectConfigValidation(
            path=str(config_path),
            ok=False,
            server_names=(),
            uses_github_token_expansion=False,
            contains_raw_secrets=False,
            errors=("Project .mcp.json is missing.",),
        )

    text = config_path.read_text(encoding="utf-8")
    contains_raw_secrets = any(pattern.search(text) for pattern in SECRET_PATTERNS)
    uses_token = GITHUB_TOKEN_REF in text

    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        return ProjectConfigValidation(
            path=str(config_path),
            ok=False,
            server_names=(),
            uses_github_token_expansion=uses_token,
            contains_raw_secrets=contains_raw_secrets,
            errors=(f"Invalid JSON: {exc}",),
        )

    servers = data.get("mcpServers")
    if not isinstance(servers, dict) or not servers:
        errors.append("mcpServers must be a non-empty object.")
        return ProjectConfigValidation(
            path=str(config_path),
            ok=False,
            server_names=(),
            uses_github_token_expansion=uses_token,
            contains_raw_secrets=contains_raw_secrets,
            errors=tuple(errors),
        )

    github = servers.get("github")
    if not isinstance(github, dict):
        errors.append("Expected a github server entry for the official remote.")
    else:
        if github.get("type") != "http":
            errors.append('github server must use "type": "http".')
        if not str(github.get("url", "")).startswith("https://"):
            errors.append("github server must use an https remote URL.")
        auth = (github.get("headers") or {}).get("Authorization", "")
        if GITHUB_TOKEN_REF not in auth:
            errors.append(
                "github Authorization header must reference ${GITHUB_TOKEN}."
            )

    if contains_raw_secrets:
        errors.append("Raw secrets must not appear in project .mcp.json.")

    server_names = tuple(servers.keys())
    return ProjectConfigValidation(
        path=str(config_path),
        ok=not errors,
        server_names=server_names,
        uses_github_token_expansion=uses_token,
        contains_raw_secrets=contains_raw_secrets,
        errors=tuple(errors),
    )
