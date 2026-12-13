from __future__ import annotations

from typing import Any

from mcp_structured_errors.database import EMPTY_CUSTOMER_IDS, find_customer
from mcp_structured_errors.errors import (
    business_error,
    permission_error,
    transient_access_failure,
    transient_timeout_error,
    validation_error,
)
from mcp_structured_errors.models import FailureMode, ToolDefinition

FAILURE_MODES = (
    "none",
    "timeout",
    "invalid_id",
    "refund_limit",
    "access_denied",
    "empty",
    "access_failure",
)

CUSTOMER_LOOKUP_TOOL = ToolDefinition(
    name="customer_lookup",
    description="Query a mock customer database and return structured success or error responses.",
    input_schema={
        "type": "object",
        "properties": {
            "customer_id": {"type": "string"},
            "failure_mode": {
                "type": "string",
                "enum": list(FAILURE_MODES),
                "default": "none",
            },
        },
        "required": ["customer_id", "failure_mode"],
        "additionalProperties": False,
    },
)


def customer_lookup(
    *, customer_id: str, failure_mode: FailureMode = "none"
) -> dict[str, Any]:
    if failure_mode == "timeout":
        return transient_timeout_error()
    if failure_mode == "invalid_id":
        return validation_error()
    if failure_mode == "refund_limit":
        return business_error()
    if failure_mode == "access_denied":
        return permission_error()
    if failure_mode == "access_failure":
        return transient_access_failure()
    if failure_mode == "empty" or customer_id in EMPTY_CUSTOMER_IDS:
        return _success([])

    return _success([_customer_to_dict(customer) for customer in find_customer(customer_id)])


def _success(customers: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "isError": False,
        "resultCount": len(customers),
        "customers": customers,
    }


def _customer_to_dict(customer) -> dict[str, Any]:
    return {
        "customer_id": customer.customer_id,
        "name": customer.name,
        "email": customer.email,
        "refund_limit": customer.refund_limit,
    }
