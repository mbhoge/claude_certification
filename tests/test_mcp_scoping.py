from __future__ import annotations

import json
from pathlib import Path

from mcp_scoping.project_config import (
    default_project_mcp_path,
    validate_project_mcp_json,
)
from mcp_scoping.resources import SCHEMA_URI, list_resources, read_resource
from mcp_scoping.selection import select_tool
from mcp_scoping.tools import BUILTIN_GREP, MCP_TOOLS, SEARCH_CODEBASE, sentence_count
from mcp_scoping.user_config import (
    EXPERIMENTAL_SERVER_NAME,
    merge_experimental_user_server,
)


def test_project_mcp_json_uses_github_token_expansion_without_secrets() -> None:
    path = default_project_mcp_path()
    assert path.exists()
    text = path.read_text(encoding="utf-8")
    data = json.loads(text)
    github = data["mcpServers"]["github"]

    assert github["type"] == "http"
    assert github["url"].startswith("https://")
    assert "${GITHUB_TOKEN}" in github["headers"]["Authorization"]
    assert "github_pat_" not in text
    assert "ghp_" not in text

    validation = validate_project_mcp_json()
    assert validation.ok
    assert validation.uses_github_token_expansion
    assert validation.contains_raw_secrets is False
    assert "github" in validation.server_names


def test_user_config_merge_is_outside_repository(tmp_path: Path) -> None:
    target = tmp_path / ".claude.json"
    result = merge_experimental_user_server(path=target, write=True)

    assert result.outside_repository is True
    assert result.server_name == EXPERIMENTAL_SERVER_NAME
    assert result.merged is True

    saved = json.loads(target.read_text(encoding="utf-8"))
    entry = saved["mcpServers"][EXPERIMENTAL_SERVER_NAME]
    assert "command" in entry
    assert "args" in entry


def test_schema_resource_exposes_catalogue_contract() -> None:
    resources = list_resources()
    assert len(resources) == 1

    resource = read_resource(SCHEMA_URI)
    assert resource.uri == "db://schema/main"
    assert resource.name == "Main database schema"
    assert resource.mime_type == "application/json"
    assert "exploratory" in resource.description.lower() or "catalogue" in resource.description.lower()

    table_names = {table["name"] for table in resource.contents["tables"]}
    assert {"customers", "orders", "refunds"} <= table_names
    customers = next(
        table for table in resource.contents["tables"] if table["name"] == "customers"
    )
    assert any(column["name"] == "customer_id" for column in customers["columns"])


def test_mcp_tool_descriptions_are_detailed_and_beat_grep() -> None:
    for tool in MCP_TOOLS:
        assert sentence_count(tool.description) >= 3
        assert sentence_count(tool.description) <= 5

    assert "Grep" in SEARCH_CODEBASE.description
    assert "semantic" in SEARCH_CODEBASE.description.lower()
    assert sentence_count(BUILTIN_GREP.description) == 1

    result = select_tool(
        "Locate the refund prerequisite gate by semantic meaning rather than exact text"
    )
    assert result.selected_tool == "search_codebase"
    assert result.candidates[0] == "search_codebase"
    assert "Grep" in result.candidates
