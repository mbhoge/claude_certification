from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Literal


class AgentRole(str, Enum):
    WEB_SEARCH = "web_search"
    DOCUMENT_ANALYSIS = "document_analysis"
    SYNTHESIS = "synthesis"


ToolChoiceMode = Literal["auto", "any"] | dict[str, str]


@dataclass(frozen=True)
class ToolDefinition:
    name: str
    description: str
    input_schema: dict[str, Any]
    handler_key: str


@dataclass(frozen=True)
class AgentConfig:
    role: AgentRole
    description: str
    tools: tuple[ToolDefinition, ...]
    first_tool_choice: ToolChoiceMode = "auto"
    subsequent_tool_choice: ToolChoiceMode = "auto"

    @property
    def tool_names(self) -> tuple[str, ...]:
        return tuple(tool.name for tool in self.tools)


@dataclass(frozen=True)
class ToolCallRecord:
    agent: AgentRole
    tool_name: str
    tool_choice: ToolChoiceMode
    input: dict[str, Any]
    result: dict[str, Any]
    allowed: bool
    misuse: bool = False


@dataclass(frozen=True)
class AgentRunResult:
    agent: AgentRole
    tool_calls: tuple[ToolCallRecord, ...]
    evidence: tuple[dict[str, Any], ...] = ()

    @property
    def tools_used(self) -> tuple[str, ...]:
        return tuple(call.tool_name for call in self.tool_calls if call.allowed)


@dataclass(frozen=True)
class CoordinationResult:
    query: str
    agent_results: tuple[AgentRunResult, ...]
    call_log: tuple[ToolCallRecord, ...]
    briefing: str
    cross_role_misuse_count: int

    @property
    def agents_used(self) -> tuple[AgentRole, ...]:
        return tuple(result.agent for result in self.agent_results)
