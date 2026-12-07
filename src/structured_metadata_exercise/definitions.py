from __future__ import annotations

from structured_metadata_exercise.models import (
    CoordinatorConfig,
    SubagentDefinition,
    SubagentName,
)


WEB_SEARCH_AGENT = SubagentDefinition(
    name=SubagentName.WEB_SEARCH,
    description=(
        "Searches public sources for the assigned topic and returns claims with "
        "source URLs, source titles, retrieval metadata, and confidence."
    ),
    system_prompt=(
        "You are an isolated web-search subagent. Use only search and fetch "
        "tools. Return structured Finding objects; do not omit source_url."
    ),
    tools=("WebSearch", "WebFetch"),
)


DOCUMENT_ANALYSIS_AGENT = SubagentDefinition(
    name=SubagentName.DOCUMENT_ANALYSIS,
    description=(
        "Analyzes supplied documents for the assigned topic and returns findings "
        "with document names, page numbers, and confidence."
    ),
    system_prompt=(
        "You are an isolated document-analysis subagent. Use only file reading "
        "tools. Return structured Finding objects; do not omit document_name or "
        "page_number."
    ),
    tools=("Read", "Grep", "Glob"),
)


SYNTHESIS_AGENT = SubagentDefinition(
    name=SubagentName.SYNTHESIS,
    description=(
        "Synthesizes only the structured findings supplied by the coordinator and "
        "preserves every citation field."
    ),
    system_prompt=(
        "Use only the complete findings array in your prompt. Every factual claim "
        "must cite source_url and page_number."
    ),
    tools=(),
)


DEFAULT_COORDINATOR_CONFIG = CoordinatorConfig(
    # Agent is the current Claude Code spelling; Task is kept as the exam alias.
    allowed_tools=("Agent", "Task", "WebSearch", "WebFetch", "Read", "Grep", "Glob"),
    agents={
        SubagentName.WEB_SEARCH: WEB_SEARCH_AGENT,
        SubagentName.DOCUMENT_ANALYSIS: DOCUMENT_ANALYSIS_AGENT,
        SubagentName.SYNTHESIS: SYNTHESIS_AGENT,
    },
)
