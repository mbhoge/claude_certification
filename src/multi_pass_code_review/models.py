from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

Severity = Literal["low", "medium", "high", "critical"]
CrossFileIssueType = Literal["data_flow", "api_consistency", "pattern_consistency"]


@dataclass(frozen=True)
class SourceFile:
    path: Path
    content: str
    index: int

    @property
    def name(self) -> str:
        return self.path.name

    def line_number_for(self, needle: str) -> int | None:
        for line_number, line in enumerate(self.content.splitlines(), start=1):
            if needle in line:
                return line_number
        return None


@dataclass(frozen=True)
class Finding:
    file_path: str
    line: int
    severity: Severity
    message: str
    pattern_id: str


@dataclass(frozen=True)
class FileReview:
    file_path: str
    bug_count: int
    findings: list[Finding]
    analysis_depth: int
    notes: str


@dataclass(frozen=True)
class CrossFileIssue:
    issue_type: CrossFileIssueType
    severity: Severity
    files: tuple[str, ...]
    message: str


@dataclass(frozen=True)
class SinglePassReview:
    file_reviews: list[FileReview]
    total_issues: int
    contradictory_patterns: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class MultiPassReview:
    file_reviews: list[FileReview]
    cross_file_issues: list[CrossFileIssue]
    total_issues: int


@dataclass(frozen=True)
class ComparisonRow:
    file_path: str
    single_pass_issues: int
    multi_pass_issues: int
    single_pass_depth: int
    multi_pass_depth: int


@dataclass(frozen=True)
class ComparisonReport:
    rows: list[ComparisonRow]
    single_pass_total: int
    multi_pass_total: int
    cross_file_only_count: int
    dilution_artifacts: list[str]


@dataclass(frozen=True)
class PipelineResult:
    single_pass: SinglePassReview
    multi_pass: MultiPassReview
    comparison: ComparisonReport
