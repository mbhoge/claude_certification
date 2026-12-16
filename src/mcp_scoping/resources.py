from __future__ import annotations

from typing import Any

from mcp_scoping.models import McpResource

SCHEMA_URI = "db://schema/main"

SCHEMA_CATALOGUE: dict[str, Any] = {
    "database": "main",
    "tables": [
        {
            "name": "customers",
            "columns": [
                {"name": "customer_id", "type": "TEXT"},
                {"name": "name", "type": "TEXT"},
                {"name": "email", "type": "TEXT"},
                {"name": "created_at", "type": "DATETIME"},
            ],
        },
        {
            "name": "orders",
            "columns": [
                {"name": "order_id", "type": "TEXT"},
                {"name": "customer_id", "type": "TEXT"},
                {"name": "amount", "type": "REAL"},
                {"name": "status", "type": "TEXT"},
            ],
        },
        {
            "name": "refunds",
            "columns": [
                {"name": "refund_id", "type": "TEXT"},
                {"name": "order_id", "type": "TEXT"},
                {"name": "amount", "type": "REAL"},
                {"name": "reason", "type": "TEXT"},
            ],
        },
    ],
}

MAIN_SCHEMA_RESOURCE = McpResource(
    uri=SCHEMA_URI,
    name="Main database schema",
    description=(
        "Catalogue of tables and column types for agent visibility without "
        "exploratory list/describe calls"
    ),
    mime_type="application/json",
    contents=SCHEMA_CATALOGUE,
)


def list_resources() -> tuple[McpResource, ...]:
    return (MAIN_SCHEMA_RESOURCE,)


def read_resource(uri: str) -> McpResource:
    for resource in list_resources():
        if resource.uri == uri:
            return resource
    raise KeyError(f"Unknown resource URI: {uri}")


def resource_as_mcp_dict(resource: McpResource) -> dict[str, Any]:
    return {
        "uri": resource.uri,
        "name": resource.name,
        "description": resource.description,
        "mimeType": resource.mime_type,
        "contents": resource.contents,
    }
