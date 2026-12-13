from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal
from uuid import uuid4

Severity = Literal["low", "medium", "high", "critical"]

SESSION_NAME = "ten-file-codebase-audit"
CHANGED_FILES = ("02_auth.ts", "05_payments.ts", "09_reports.ts")


@dataclass(frozen=True)
class Finding:
    file_name: str
    issue: str
    severity: Severity
    recommendation: str
    line: int
    pattern_id: str


@dataclass(frozen=True)
class FileReadToolResult:
    file_name: str
    content: str


@dataclass
class SessionRecord:
    name: str
    session_id: str = field(default_factory=lambda: f"session-{uuid4().hex[:8]}")
    tool_results: list[FileReadToolResult] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)
    prompt_history: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class SummaryItem:
    file_name: str
    issues: tuple[str, ...]
    severity: Severity
    recommendation: str


@dataclass(frozen=True)
class StructuredSummary:
    session_name: str
    items: tuple[SummaryItem, ...]

    def as_prompt_context(self) -> str:
        lines = [f"Prior session summary for {self.session_name}:"]
        for item in self.items:
            issues = "; ".join(item.issues)
            lines.append(
                f"- {item.file_name}: severity={item.severity}; issues={issues}; recommendation={item.recommendation}"
            )
        return "\n".join(lines)


@dataclass(frozen=True)
class FixResult:
    changed_files: tuple[str, ...]


@dataclass(frozen=True)
class AdviceItem:
    file_name: str
    message: str
    stale: bool
    evidence: str


@dataclass(frozen=True)
class AdviceReport:
    session_name: str
    reanalyzed_files: tuple[str, ...]
    advice: tuple[AdviceItem, ...]

    @property
    def contradiction_count(self) -> int:
        return sum(1 for item in self.advice if item.stale)


@dataclass(frozen=True)
class ComparisonReport:
    stale_contradiction_count: int
    resume_recommends_fixed_issues: bool
    fresh_matches_current_state: bool
    resume_reanalyzed_files: tuple[str, ...]
    fresh_reanalyzed_files: tuple[str, ...]
    verdict: str


@dataclass(frozen=True)
class PipelineResult:
    initial_session: SessionRecord
    summary: StructuredSummary
    fixes: FixResult
    stale_resume: AdviceReport
    fresh_start: AdviceReport
    comparison: ComparisonReport
