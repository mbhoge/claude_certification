from __future__ import annotations

from spoke_tool_assignment.models import AgentConfig, AgentRole
from spoke_tool_assignment.tools import (
    CITE_PAGES,
    COMPILE_REPORT,
    EXTRACT_METADATA,
    EXTRACT_PASSAGES,
    FETCH_SEARCH_RESULT,
    FILTER_BY_RECENCY,
    FORMAT_EXECUTIVE_SUMMARY,
    LOAD_DOCUMENT,
    MERGE_CITATIONS,
    RANK_SOURCES,
    SCORE_CONFIDENCE,
    SEARCH_WEB,
    SUMMARIZE_DOCUMENT,
    SUMMARIZE_SERP,
    VERIFY_FACT,
)

WEB_SEARCH_AGENT = AgentConfig(
    role=AgentRole.WEB_SEARCH,
    description="Finds and ranks recent public web sources for the research query.",
    tools=(
        SEARCH_WEB,
        FETCH_SEARCH_RESULT,
        RANK_SOURCES,
        FILTER_BY_RECENCY,
        SUMMARIZE_SERP,
    ),
)

DOCUMENT_ANALYSIS_AGENT = AgentConfig(
    role=AgentRole.DOCUMENT_ANALYSIS,
    description=(
        "Loads validated documents and extracts cited findings. First call must use "
        "forced extract_metadata."
    ),
    tools=(
        EXTRACT_METADATA,
        LOAD_DOCUMENT,
        EXTRACT_PASSAGES,
        SUMMARIZE_DOCUMENT,
        CITE_PAGES,
    ),
    first_tool_choice={"type": "tool", "name": "extract_metadata"},
    subsequent_tool_choice="auto",
)

SYNTHESIS_AGENT = AgentConfig(
    role=AgentRole.SYNTHESIS,
    description=(
        "Compiles spoke evidence into a briefing and uses scoped verify_fact for "
        "simple single-source checks only."
    ),
    tools=(
        COMPILE_REPORT,
        VERIFY_FACT,
        MERGE_CITATIONS,
        SCORE_CONFIDENCE,
        FORMAT_EXECUTIVE_SUMMARY,
    ),
)

AGENT_CONFIGS = {
    AgentRole.WEB_SEARCH: WEB_SEARCH_AGENT,
    AgentRole.DOCUMENT_ANALYSIS: DOCUMENT_ANALYSIS_AGENT,
    AgentRole.SYNTHESIS: SYNTHESIS_AGENT,
}

ANTI_PATTERN_TOOL_COUNT = 18
