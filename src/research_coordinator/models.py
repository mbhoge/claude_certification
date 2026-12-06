from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class CoverageLevel(str, Enum):
    WELL_COVERED = "well_covered"
    PARTIAL = "partial"
    MISSING = "missing"


class Subtopic(BaseModel):
    name: str
    description: str
    required: bool = True


class SubagentKind(str, Enum):
    WEB_SEARCH = "web_search"
    DOCUMENT_ANALYSIS = "document_analysis"


class SubagentRequest(BaseModel):
    original_topic: str
    assigned_subtopic: Subtopic
    research_goal: str
    prior_findings: list[str] = Field(default_factory=list)
    iteration: int = 1
    targeted_gap: str | None = None


class SubagentResult(BaseModel):
    agent_kind: SubagentKind
    assigned_subtopic: str
    findings: list[str] = Field(default_factory=list)
    evidence_summary: str = ""
    limitations: list[str] = Field(default_factory=list)
    unanswered_questions: list[str] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0, default=0.0)
    iteration: int = 1


class CoverageStatus(BaseModel):
    subtopic: str
    level: CoverageLevel
    reason: str
    contributing_agents: list[SubagentKind] = Field(default_factory=list)
    finding_count: int = 0


class CoverageAssessment(BaseModel):
    statuses: list[CoverageStatus]
    completeness: float = Field(ge=0.0, le=1.0)
    sufficient: bool

    @property
    def gaps(self) -> list[CoverageStatus]:
        return [
            status
            for status in self.statuses
            if status.level in {CoverageLevel.MISSING, CoverageLevel.PARTIAL}
        ]


class IterationRecord(BaseModel):
    iteration: int
    delegated_subtopics: list[str]
    gap_subtopics: list[str]
    completeness: float


class ResearchReport(BaseModel):
    topic: str
    research_goal: str
    subtopics: list[Subtopic]
    results: list[SubagentResult]
    coverage: CoverageAssessment
    iteration_history: list[IterationRecord]
    summary: str
