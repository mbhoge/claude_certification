from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

HookEvent = Literal["PreToolUse", "PostToolUse"]
PermissionDecision = Literal["allow", "deny"]


@dataclass(frozen=True)
class ToolDefinition:
    name: str
    description: str
    input_schema: dict[str, Any]


@dataclass(frozen=True)
class ToolCall:
    name: str
    input: dict[str, Any]


@dataclass(frozen=True)
class HookDecision:
    permission_decision: PermissionDecision
    permission_decision_reason: str | None = None

    @property
    def is_allowed(self) -> bool:
        return self.permission_decision == "allow"


@dataclass(frozen=True)
class HookOutput:
    event: HookEvent
    tool_name: str
    updated_tool_output: dict[str, Any] | None = None
    permission_decision: PermissionDecision | None = None
    permission_decision_reason: str | None = None


@dataclass
class SessionState:
    aml_passed: bool = False
    execution_counts: dict[str, int] = field(default_factory=dict)
    model_outputs: list[dict[str, Any]] = field(default_factory=list)

    def record_execution(self, tool_name: str) -> None:
        self.execution_counts[tool_name] = self.execution_counts.get(tool_name, 0) + 1


@dataclass(frozen=True)
class ToolRunResult:
    tool_name: str
    executed: bool
    raw_output: dict[str, Any] | None = None
    model_output: dict[str, Any] | None = None
    pre_hook: HookOutput | None = None
    post_hook: HookOutput | None = None
