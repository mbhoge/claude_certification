from __future__ import annotations

from typing import Any

from mcp_structured_errors.models import ErrorCategory


def structured_error(
    *,
    error_category: ErrorCategory,
    is_retryable: bool,
    description: str,
) -> dict[str, Any]:
    return {
        "isError": True,
        "error": {
            "errorCategory": error_category,
            "isRetryable": is_retryable,
            "description": description,
        },
    }


def transient_timeout_error() -> dict[str, Any]:
    return structured_error(
        error_category="transient",
        is_retryable=True,
        description="The customer database timed out. Retry with backoff before escalating.",
    )


def validation_error() -> dict[str, Any]:
    return structured_error(
        error_category="validation",
        is_retryable=False,
        description="The customer identifier is not in the expected cus_#### format. Reformat the input before retrying.",
    )


def business_error() -> dict[str, Any]:
    return structured_error(
        error_category="business",
        is_retryable=False,
        description="Refund exceeds the policy limit. Escalate to a human reviewer; do not retry.",
    )


def permission_error() -> dict[str, Any]:
    return structured_error(
        error_category="permission",
        is_retryable=False,
        description="The caller lacks permission for this customer lookup. Request elevated credentials before continuing.",
    )


def transient_access_failure() -> dict[str, Any]:
    return structured_error(
        error_category="transient",
        is_retryable=True,
        description="Temporary access to the lookup service failed. Retry with backoff because this is not an empty result.",
    )
