from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from agent_sdk_hooks.models import HookOutput, SessionState, ToolCall

REFUND_LIMIT = 500
MIXED_FORMAT_TOOLS = {"tool_a", "tool_b", "tool_c"}
NUMERIC_STATUS_MAP = {0: "pending", 1: "processed", 2: "failed"}
LETTER_STATUS_MAP = {"P": "pending", "S": "processed", "F": "failed"}


class HookRunner:
    def __init__(self, session_state: SessionState | None = None) -> None:
        self.session_state = session_state or SessionState()

    def run_pre_tool_use(self, tool_call: ToolCall) -> HookOutput:
        if tool_call.name == "process_refund":
            amount = float(tool_call.input["amount"])
            if amount > REFUND_LIMIT:
                return HookOutput(
                    event="PreToolUse",
                    tool_name=tool_call.name,
                    permission_decision="deny",
                    permission_decision_reason=(
                        "Refund denied: amounts above 500 require human escalation."
                    ),
                )

        if tool_call.name == "transfer_funds" and not self.session_state.aml_passed:
            return HookOutput(
                event="PreToolUse",
                tool_name=tool_call.name,
                permission_decision="deny",
                permission_decision_reason=(
                    "Transfer denied: aml_check must return pass in this session."
                ),
            )

        return HookOutput(
            event="PreToolUse",
            tool_name=tool_call.name,
            permission_decision="allow",
        )

    def run_post_tool_use(
        self,
        *,
        tool_name: str,
        tool_output: dict[str, Any],
    ) -> HookOutput:
        updated_output = tool_output
        if tool_name in MIXED_FORMAT_TOOLS:
            updated_output = normalize_tool_output(tool_output)

        if tool_name == "aml_check" and tool_output.get("status") == "pass":
            self.session_state.aml_passed = True

        self.session_state.model_outputs.append(updated_output)
        return HookOutput(
            event="PostToolUse",
            tool_name=tool_name,
            updated_tool_output=updated_output,
        )


def normalize_tool_output(tool_output: dict[str, Any]) -> dict[str, Any]:
    normalized = dict(tool_output)
    normalized["date"] = normalize_date(tool_output["date"])
    normalized["status"] = normalize_status(tool_output["status"])
    return normalized


def normalize_date(value: object) -> str:
    if isinstance(value, int | float):
        return datetime.fromtimestamp(value, tz=timezone.utc).date().isoformat()
    if isinstance(value, str) and "/" in value:
        return datetime.strptime(value, "%d/%m/%Y").date().isoformat()
    if isinstance(value, str):
        return datetime.fromisoformat(value).date().isoformat()
    raise ValueError(f"Unsupported date value: {value!r}")


def normalize_status(value: object) -> str:
    if isinstance(value, int):
        return NUMERIC_STATUS_MAP[value]
    if isinstance(value, str) and len(value) == 1:
        return LETTER_STATUS_MAP[value.upper()]
    if isinstance(value, str):
        return value.casefold()
    raise ValueError(f"Unsupported status value: {value!r}")
