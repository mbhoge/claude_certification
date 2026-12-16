from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

ConfigScope = Literal["project", "user"]
ServerTransport = Literal["http", "stdio"]


@dataclass(frozen=True)
class McpServerConfig:
    name: str
    scope: ConfigScope
    transport: ServerTransport
    url: str | None = None
    command: str | None = None
    args: tuple[str, ...] = ()
    headers: dict[str, str] | None = None


@dataclass(frozen=True)
class McpResource:
    uri: str
    name: str
    description: str
    mime_type: str
    contents: dict[str, Any]


@dataclass(frozen=True)
class ToolDefinition:
    name: str
    description: str
    input_schema: dict[str, Any]
    source: Literal["mcp", "builtin"] = "mcp"


@dataclass(frozen=True)
class ProjectConfigValidation:
    path: str
    ok: bool
    server_names: tuple[str, ...]
    uses_github_token_expansion: bool
    contains_raw_secrets: bool
    errors: tuple[str, ...] = ()


@dataclass(frozen=True)
class UserConfigMergeResult:
    path: str
    outside_repository: bool
    server_name: str
    created: bool
    merged: bool


@dataclass(frozen=True)
class ToolSelectionResult:
    query: str
    selected_tool: str
    candidates: tuple[str, ...]
    reason: str
