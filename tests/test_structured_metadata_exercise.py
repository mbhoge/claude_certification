from __future__ import annotations

import time

from structured_metadata_exercise.coordinator import StructuredMetadataCoordinator
from structured_metadata_exercise.definitions import (
    DEFAULT_COORDINATOR_CONFIG,
    DOCUMENT_ANALYSIS_AGENT,
    WEB_SEARCH_AGENT,
)
from structured_metadata_exercise.models import (
    Finding,
    ResearchRequest,
    SubagentName,
    SubagentResult,
    SynthesisClaim,
)
from structured_metadata_exercise.synthesis import validate_attribution


def test_coordinator_config_allows_subagent_spawning() -> None:
    assert DEFAULT_COORDINATOR_CONFIG.supports_subagent_spawning()
    assert {"Agent", "Task"} <= set(DEFAULT_COORDINATOR_CONFIG.allowed_tools)


def test_subagent_definitions_have_scoped_tools() -> None:
    assert WEB_SEARCH_AGENT.tools == ("WebSearch", "WebFetch")
    assert DOCUMENT_ANALYSIS_AGENT.tools == ("Read", "Grep", "Glob")
    assert "Agent" not in WEB_SEARCH_AGENT.tools
    assert "Agent" not in DOCUMENT_ANALYSIS_AGENT.tools


def test_metadata_is_preserved_end_to_end() -> None:
    report = StructuredMetadataCoordinator().research("structured metadata")

    assert report.is_fully_attributed
    assert {claim.retrieved_by for claim in report.claims} == {
        SubagentName.WEB_SEARCH,
        SubagentName.DOCUMENT_ANALYSIS,
    }
    assert all(claim.source_url for claim in report.claims)
    assert all(claim.document_name for claim in report.claims)
    assert all(claim.page_number >= 1 for claim in report.claims)


def test_synthesis_rejects_unattributed_claims() -> None:
    unattributed_claim = SynthesisClaim(
        claim="A claim without URL attribution should fail.",
        analysis="This simulates metadata stripped before synthesis.",
        source_url="",
        document_name="source.md",
        page_number=1,
        confidence=0.5,
        retrieved_by=SubagentName.SYNTHESIS,
    )

    errors = validate_attribution((unattributed_claim,))

    assert errors == ["Claim 1 is missing source_url."]


def test_parallel_research_step_waits_for_both_results() -> None:
    def web_agent(request: ResearchRequest) -> SubagentResult:
        time.sleep(0.2)
        return SubagentResult(
            agent_name=SubagentName.WEB_SEARCH,
            findings=(
                Finding(
                    claim=f"Web claim for {request.topic}",
                    analysis="Web analysis",
                    source_url="https://example.com/web",
                    document_name="web-source",
                    page_number=1,
                    confidence=0.8,
                    retrieved_by=SubagentName.WEB_SEARCH,
                ),
            ),
        )

    def doc_agent(request: ResearchRequest) -> SubagentResult:
        time.sleep(0.2)
        return SubagentResult(
            agent_name=SubagentName.DOCUMENT_ANALYSIS,
            findings=(
                Finding(
                    claim=f"Document claim for {request.topic}",
                    analysis="Document analysis",
                    source_url="file://doc.md",
                    document_name="doc.md",
                    page_number=2,
                    confidence=0.9,
                    retrieved_by=SubagentName.DOCUMENT_ANALYSIS,
                ),
            ),
        )

    coordinator = StructuredMetadataCoordinator(
        web_search_agent=web_agent,
        document_analysis_agent=doc_agent,
    )
    start = time.perf_counter()
    results = coordinator.spawn_research_subagents_parallel(
        ResearchRequest(topic="parallelism", goal="test parallel fanout")
    )
    elapsed = time.perf_counter() - start

    assert len(results) == 2
    assert elapsed < 0.35
