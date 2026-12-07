from __future__ import annotations

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

from structured_metadata_exercise.definitions import DEFAULT_COORDINATOR_CONFIG
from structured_metadata_exercise.models import (
    CoordinatorConfig,
    Finding,
    ResearchRequest,
    SubagentName,
    SubagentResult,
    SynthesisReport,
)
from structured_metadata_exercise.synthesis import synthesize_with_attribution

SubagentCallable = Callable[[ResearchRequest], SubagentResult]


class StructuredMetadataCoordinator:
    """Python equivalent of an Agent SDK coordinator for the metadata exercise."""

    def __init__(
        self,
        *,
        config: CoordinatorConfig = DEFAULT_COORDINATOR_CONFIG,
        web_search_agent: SubagentCallable | None = None,
        document_analysis_agent: SubagentCallable | None = None,
    ) -> None:
        if not config.supports_subagent_spawning():
            raise ValueError("Coordinator allowed_tools must include Agent or Task.")

        self.config = config
        self.web_search_agent = web_search_agent or self._offline_web_search_agent
        self.document_analysis_agent = (
            document_analysis_agent or self._offline_document_analysis_agent
        )

    def research(self, topic: str) -> SynthesisReport:
        request = ResearchRequest(
            topic=topic,
            goal=(
                "Collect source-attributed findings from web search and document "
                "analysis, then synthesize without stripping metadata."
            ),
        )
        subagent_results = self.spawn_research_subagents_parallel(request)
        findings = tuple(
            finding
            for result in subagent_results
            for finding in result.findings
        )
        return synthesize_with_attribution(topic=topic, findings=findings)

    def spawn_research_subagents_parallel(
        self,
        request: ResearchRequest,
    ) -> tuple[SubagentResult, SubagentResult]:
        """Model two Task/Agent tool calls emitted in the same coordinator turn."""
        with ThreadPoolExecutor(max_workers=2) as executor:
            web_future = executor.submit(self.web_search_agent, request)
            doc_future = executor.submit(self.document_analysis_agent, request)
            return (web_future.result(), doc_future.result())

    def _offline_web_search_agent(self, request: ResearchRequest) -> SubagentResult:
        return SubagentResult(
            agent_name=SubagentName.WEB_SEARCH,
            findings=(
                Finding(
                    claim=(
                        f"Public sources describe {request.topic} as requiring "
                        "source-level attribution during synthesis."
                    ),
                    analysis=(
                        "The web finding demonstrates why URLs and titles must "
                        "travel with each claim."
                    ),
                    source_url="https://docs.anthropic.com/claude/docs/subagents",
                    document_name="Claude subagents documentation",
                    page_number=1,
                    confidence=0.82,
                    retrieved_by=SubagentName.WEB_SEARCH,
                ),
            ),
        )

    def _offline_document_analysis_agent(
        self,
        request: ResearchRequest,
    ) -> SubagentResult:
        return SubagentResult(
            agent_name=SubagentName.DOCUMENT_ANALYSIS,
            findings=(
                Finding(
                    claim=(
                        f"Document analysis for {request.topic} must preserve "
                        "document name and page references."
                    ),
                    analysis=(
                        "The document finding demonstrates why page_number cannot "
                        "be dropped before synthesis."
                    ),
                    source_url="file://local-study-pack/structured-context.md",
                    document_name="structured-context.md",
                    page_number=7,
                    confidence=0.88,
                    retrieved_by=SubagentName.DOCUMENT_ANALYSIS,
                ),
            ),
        )
