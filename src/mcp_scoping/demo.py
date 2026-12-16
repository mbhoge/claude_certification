from __future__ import annotations

import json

from mcp_scoping.project_config import parse_project_servers, validate_project_mcp_json
from mcp_scoping.resources import SCHEMA_URI, list_resources, resource_as_mcp_dict
from mcp_scoping.selection import select_tool
from mcp_scoping.tools import MCP_TOOLS, sentence_count
from mcp_scoping.user_config import merge_experimental_user_server


def main() -> None:
    print("# MCP Scoping Demo")
    print()
    print("## Scoping Hierarchy")
    print("| Scope | Location | Shared with team |")
    print("| --- | --- | --- |")
    print("| project | .mcp.json | yes (version-controlled) |")
    print("| user | ~/.claude.json | no (personal / experimental) |")

    validation = validate_project_mcp_json()
    print()
    print("## Project .mcp.json Validation")
    print(f"path: {validation.path}")
    print(f"ok: {validation.ok}")
    print(f"servers: {', '.join(validation.server_names)}")
    print(f"uses ${{GITHUB_TOKEN}}: {validation.uses_github_token_expansion}")
    print(f"contains raw secrets: {validation.contains_raw_secrets}")
    if validation.errors:
        for error in validation.errors:
            print(f"- error: {error}")

    for server in parse_project_servers():
        print(
            f"- project server {server.name}: type={server.transport}, "
            f"url={server.url}"
        )

    user_result = merge_experimental_user_server()
    print()
    print("## User ~/.claude.json Merge")
    print(f"path: {user_result.path}")
    print(f"outside repository: {user_result.outside_repository}")
    print(f"server: {user_result.server_name}")
    print(f"created: {user_result.created}")
    print(f"merged: {user_result.merged}")
    print("Do not stage ~/.claude.json; it is personal and not version-controlled.")

    print()
    print("## MCP Resource Catalogue")
    for resource in list_resources():
        payload = resource_as_mcp_dict(resource)
        print(f"uri: {payload['uri']}")
        print(f"name: {payload['name']}")
        print(f"mimeType: {payload['mimeType']}")
        print(f"description: {payload['description']}")
        print("contents:")
        print(json.dumps(payload["contents"], indent=2))

    print()
    print("## Enhanced Tool Descriptions")
    for tool in MCP_TOOLS:
        print(f"- {tool.name} ({sentence_count(tool.description)} sentences)")
        print(f"  {tool.description}")

    semantic = select_tool(
        "Find the authentication flow by semantic meaning, not exact text"
    )
    print()
    print("## Tool Selection Preference")
    print(f"query: {semantic.query}")
    print(f"selected: {semantic.selected_tool}")
    print(f"candidates: {', '.join(semantic.candidates)}")
    print(f"reason: {semantic.reason}")
    print(f"schema resource available at: {SCHEMA_URI}")


if __name__ == "__main__":
    main()
