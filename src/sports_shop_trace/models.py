from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

ToolName = Literal["Grep", "Glob", "Read", "Edit", "Write"]


@dataclass(frozen=True)
class ToolCallRecord:
    tool_name: ToolName
    tool_input: dict[str, Any]
    result: Any = None
    ok: bool = True
    error: str | None = None


@dataclass(frozen=True)
class EditOutcome:
    path: str
    ok: bool
    match_count: int
    error: str | None = None
    used_write_fallback: bool = False


@dataclass(frozen=True)
class WorkflowStepResult:
    step: str
    tool_calls: tuple[ToolCallRecord, ...]
    notes: tuple[str, ...] = ()


@dataclass(frozen=True)
class WorkflowResult:
    steps: tuple[WorkflowStepResult, ...]
    tool_log_path: str
    tool_log_lines: tuple[str, ...] = ()
    exam_edit_fallback: str = "Read + Write"

    @property
    def tool_names(self) -> tuple[str, ...]:
        names: list[str] = []
        for step in self.steps:
            names.extend(call.tool_name for call in step.tool_calls)
        return tuple(names)


@dataclass(frozen=True)
class FixtureValidation:
    root: str
    ok: bool
    expected_files: tuple[str, ...]
    missing_files: tuple[str, ...] = ()
    errors: tuple[str, ...] = field(default_factory=tuple)
