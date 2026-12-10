from __future__ import annotations

from typing import Any

from agent_sdk_hooks.models import ToolDefinition


TOOL_A = ToolDefinition(
    name="tool_a",
    description="Return business data with epoch seconds and numeric status codes.",
    input_schema={
        "type": "object",
        "properties": {"record_id": {"type": "string"}},
        "required": ["record_id"],
        "additionalProperties": False,
    },
)


TOOL_B = ToolDefinition(
    name="tool_b",
    description="Return business data with ISO dates and English statuses.",
    input_schema={
        "type": "object",
        "properties": {"record_id": {"type": "string"}},
        "required": ["record_id"],
        "additionalProperties": False,
    },
)


TOOL_C = ToolDefinition(
    name="tool_c",
    description="Return business data with DD/MM/YYYY dates and letter statuses.",
    input_schema={
        "type": "object",
        "properties": {"record_id": {"type": "string"}},
        "required": ["record_id"],
        "additionalProperties": False,
    },
)


PROCESS_REFUND = ToolDefinition(
    name="process_refund",
    description="Process a customer refund.",
    input_schema={
        "type": "object",
        "properties": {
            "customer_id": {"type": "string"},
            "amount": {"type": "number", "minimum": 0.01},
        },
        "required": ["customer_id", "amount"],
        "additionalProperties": False,
    },
)


AML_CHECK = ToolDefinition(
    name="aml_check",
    description="Run AML compliance check for a transfer participant.",
    input_schema={
        "type": "object",
        "properties": {
            "customer_id": {"type": "string"},
            "risk_score": {"type": "number", "minimum": 0, "maximum": 100},
        },
        "required": ["customer_id", "risk_score"],
        "additionalProperties": False,
    },
)


TRANSFER_FUNDS = ToolDefinition(
    name="transfer_funds",
    description="Transfer funds after AML prerequisites pass.",
    input_schema={
        "type": "object",
        "properties": {
            "from_account": {"type": "string"},
            "to_account": {"type": "string"},
            "amount": {"type": "number", "minimum": 0.01},
        },
        "required": ["from_account", "to_account", "amount"],
        "additionalProperties": False,
    },
)


TOOL_DEFINITIONS = (
    TOOL_A,
    TOOL_B,
    TOOL_C,
    PROCESS_REFUND,
    AML_CHECK,
    TRANSFER_FUNDS,
)


def execute_tool(name: str, tool_input: dict[str, Any]) -> dict[str, Any]:
    handlers = {
        "tool_a": tool_a,
        "tool_b": tool_b,
        "tool_c": tool_c,
        "process_refund": process_refund,
        "aml_check": aml_check,
        "transfer_funds": transfer_funds,
    }
    if name not in handlers:
        raise ValueError(f"Unknown tool: {name}")
    return handlers[name](**tool_input)


def tool_a(*, record_id: str) -> dict[str, Any]:
    return {
        "record_id": record_id,
        "date": 1735689600,
        "status": 1,
        "source_format": "epoch_seconds_numeric_status",
    }


def tool_b(*, record_id: str) -> dict[str, Any]:
    return {
        "record_id": record_id,
        "date": "2025-01-01",
        "status": "processed",
        "source_format": "iso_string_status",
    }


def tool_c(*, record_id: str) -> dict[str, Any]:
    return {
        "record_id": record_id,
        "date": "01/01/2025",
        "status": "P",
        "source_format": "dd_mm_yyyy_letter_status",
    }


def process_refund(*, customer_id: str, amount: float) -> dict[str, Any]:
    return {
        "customer_id": customer_id,
        "amount": amount,
        "status": "processed",
        "transaction_id": f"refund_{customer_id}_{int(amount * 100)}",
    }


def aml_check(*, customer_id: str, risk_score: float) -> dict[str, Any]:
    status = "pass" if risk_score < 50 else "fail"
    return {
        "customer_id": customer_id,
        "risk_score": risk_score,
        "status": status,
    }


def transfer_funds(
    *,
    from_account: str,
    to_account: str,
    amount: float,
) -> dict[str, Any]:
    return {
        "from_account": from_account,
        "to_account": to_account,
        "amount": amount,
        "status": "processed",
        "transaction_id": f"transfer_{from_account}_{to_account}_{int(amount * 100)}",
    }
