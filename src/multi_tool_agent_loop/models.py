from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

StopReason = Literal["tool_use", "end_turn", "max_iterations"]


@dataclass(frozen=True)
class ToolDefinition:
    name: str
    description: str
    input_schema: dict[str, Any]


@dataclass(frozen=True)
class TextBlock:
    type: Literal["text"]
    text: str


@dataclass(frozen=True)
class ToolUseBlock:
    type: Literal["tool_use"]
    id: str
    name: str
    input: dict[str, Any]


ContentBlock = TextBlock | ToolUseBlock


@dataclass(frozen=True)
class ClaudeResponse:
    stop_reason: StopReason
    content: tuple[ContentBlock, ...]


@dataclass(frozen=True)
class ToolExecutionResult:
    tool_use_id: str
    name: str
    result: dict[str, Any]


@dataclass(frozen=True)
class AgentRunResult:
    final_text: str
    stop_reason: StopReason
    iterations: int
    tool_iterations: int
    messages: list[dict[str, Any]]
    tool_results: list[ToolExecutionResult] = field(default_factory=list)
    warning_triggered: bool = False
