from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class SubagentName(str, Enum):
    WEB_SEARCH = "web_search"
    DOCUMENT_ANALYSIS = "document_analysis"
    SYNTHESIS = "synthesis"


@dataclass(frozen=True)
class Finding:
    """Content plus metadata; do not strip these fields before synthesis."""

    claim: str
    analysis: str
    source_url: str
    document_name: str
    page_number: int
    confidence: float
    retrieved_by: SubagentName

    def __post_init__(self) -> None:
        if not self.claim.strip():
            raise ValueError("Finding.claim is required.")
        if not self.analysis.strip():
            raise ValueError("Finding.analysis is required.")
        if not self.source_url.strip():
            raise ValueError("Finding.source_url is required.")
        if not self.document_name.strip():
            raise ValueError("Finding.document_name is required.")
        if self.page_number < 1:
            raise ValueError("Finding.page_number must be 1 or greater.")
        if not 0 <= self.confidence <= 1:
            raise ValueError("Finding.confidence must be between 0 and 1.")


@dataclass(frozen=True)
class SubagentDefinition:
    name: SubagentName
    description: str
    system_prompt: str
    tools: tuple[str, ...]


@dataclass(frozen=True)
class CoordinatorConfig:
    allowed_tools: tuple[str, ...]
    agents: dict[SubagentName, SubagentDefinition]

    def supports_subagent_spawning(self) -> bool:
        return "Agent" in self.allowed_tools or "Task" in self.allowed_tools


@dataclass(frozen=True)
class ResearchRequest:
    topic: str
    goal: str
    output_format: str = (
        "Return Finding objects with claim, analysis, source_url, "
        "document_name, page_number, confidence, and retrieved_by."
    )


@dataclass(frozen=True)
class SubagentResult:
    agent_name: SubagentName
    findings: tuple[Finding, ...]


@dataclass(frozen=True)
class SynthesisClaim:
    claim: str
    analysis: str
    source_url: str
    document_name: str
    page_number: int
    confidence: float
    retrieved_by: SubagentName

    @classmethod
    def from_finding(cls, finding: Finding) -> "SynthesisClaim":
        return cls(
            claim=finding.claim,
            analysis=finding.analysis,
            source_url=finding.source_url,
            document_name=finding.document_name,
            page_number=finding.page_number,
            confidence=finding.confidence,
            retrieved_by=finding.retrieved_by,
        )


@dataclass(frozen=True)
class SynthesisReport:
    topic: str
    claims: tuple[SynthesisClaim, ...]
    metadata_preserved: bool
    validation_errors: tuple[str, ...] = field(default_factory=tuple)

    @property
    def is_fully_attributed(self) -> bool:
        return self.metadata_preserved and not self.validation_errors
