from __future__ import annotations

from typing import Any

from mcp_scoping.models import ToolDefinition
from mcp_scoping.resources import SCHEMA_URI, read_resource


def _schema(properties: dict[str, Any], required: list[str]) -> dict[str, Any]:
    return {
        "type": "object",
        "properties": properties,
        "required": required,
        "additionalProperties": False,
    }


SEARCH_CODEBASE = ToolDefinition(
    name="search_codebase",
    description=(
        "Perform semantic search across the repository and return ranked code "
        "snippets with file paths, symbol names, and relevance scores. Use this "
        "when you need intent-based discovery such as locating authentication "
        "flows, refund gates, or orchestration patterns by meaning rather than "
        "exact text. Prefer search_codebase over built-in Grep for semantic "
        "queries because Grep only matches literal strings and misses "
        "conceptually related code that uses different wording. Returns a JSON "
        "array of matches ready for follow-up reading."
    ),
    input_schema=_schema({"query": {"type": "string"}}, ["query"]),
    source="mcp",
)

QUERY_SCHEMA = ToolDefinition(
    name="query_schema",
    description=(
        "Read the published MCP schema resource and return table and column "
        "metadata for the requested database. Use this when an agent needs "
        "immediate structural visibility before writing SQL or describing "
        "entities. Prefer query_schema over exploratory list_tables and "
        "describe_table fan-out because the schema catalogue is already "
        "exposed as a resource at db://schema/main. Returns structured JSON "
        "with table names, column names, and column types."
    ),
    input_schema=_schema(
        {"resource_uri": {"type": "string", "default": SCHEMA_URI}},
        [],
    ),
    source="mcp",
)

BUILTIN_GREP = ToolDefinition(
    name="Grep",
    description="Search files for a regex pattern.",
    input_schema=_schema({"pattern": {"type": "string"}}, ["pattern"]),
    source="builtin",
)

MCP_TOOLS = (SEARCH_CODEBASE, QUERY_SCHEMA)
ALL_TOOLS = MCP_TOOLS + (BUILTIN_GREP,)


def sentence_count(description: str) -> int:
    parts = [part.strip() for part in description.replace("!", ".").split(".")]
    return len([part for part in parts if part])


def search_codebase(query: str) -> dict[str, Any]:
    return {
        "query": query,
        "matches": [
            {
                "path": "src/mcp_scoping/tools.py",
                "symbol": "SEARCH_CODEBASE",
                "score": 0.94,
                "snippet": "Prefer search_codebase over built-in Grep for semantic queries",
            }
        ],
    }


def query_schema(resource_uri: str = SCHEMA_URI) -> dict[str, Any]:
    resource = read_resource(resource_uri)
    return {
        "uri": resource.uri,
        "mimeType": resource.mime_type,
        "schema": resource.contents,
    }
