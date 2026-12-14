from __future__ import annotations

from typing import Any
from urllib.parse import urlparse

from spoke_tool_assignment.models import ToolDefinition

DOCUMENT_EXTENSIONS = (".pdf", ".docx", ".html", ".htm", ".md", ".txt")
TRUSTED_DOCUMENT_DOMAINS = (
    "docs.example.com",
    "policy.example.org",
    "reports.example.gov",
)


def _schema(properties: dict[str, Any], required: list[str]) -> dict[str, Any]:
    return {
        "type": "object",
        "properties": properties,
        "required": required,
        "additionalProperties": False,
    }


SEARCH_WEB = ToolDefinition(
    name="search_web",
    description="Search the public web for recent sources matching a research query.",
    input_schema=_schema({"query": {"type": "string"}}, ["query"]),
    handler_key="search_web",
)

FETCH_SEARCH_RESULT = ToolDefinition(
    name="fetch_search_result",
    description="Fetch a previously ranked search result page for web-search analysis.",
    input_schema=_schema({"url": {"type": "string"}}, ["url"]),
    handler_key="fetch_search_result",
)

RANK_SOURCES = ToolDefinition(
    name="rank_sources",
    description="Rank web sources by relevance and credibility for the assigned query.",
    input_schema=_schema(
        {"sources": {"type": "array", "items": {"type": "string"}}},
        ["sources"],
    ),
    handler_key="rank_sources",
)

FILTER_BY_RECENCY = ToolDefinition(
    name="filter_by_recency",
    description="Keep only web sources newer than the provided year threshold.",
    input_schema=_schema(
        {
            "sources": {"type": "array", "items": {"type": "string"}},
            "min_year": {"type": "integer"},
        },
        ["sources", "min_year"],
    ),
    handler_key="filter_by_recency",
)

SUMMARIZE_SERP = ToolDefinition(
    name="summarize_serp",
    description="Summarize search-engine result pages into short web evidence notes.",
    input_schema=_schema({"query": {"type": "string"}}, ["query"]),
    handler_key="summarize_serp",
)

EXTRACT_METADATA = ToolDefinition(
    name="extract_metadata",
    description="Mandatory first step: extract document title, author, and page count.",
    input_schema=_schema({"document_url": {"type": "string"}}, ["document_url"]),
    handler_key="extract_metadata",
)

LOAD_DOCUMENT = ToolDefinition(
    name="load_document",
    description=(
        "Load a document URL after validating document file extensions or trusted "
        "document domains. Rejects arbitrary fetch targets."
    ),
    input_schema=_schema({"document_url": {"type": "string"}}, ["document_url"]),
    handler_key="load_document",
)

EXTRACT_PASSAGES = ToolDefinition(
    name="extract_passages",
    description="Extract relevant passages from an already loaded document.",
    input_schema=_schema(
        {"document_id": {"type": "string"}, "topic": {"type": "string"}},
        ["document_id", "topic"],
    ),
    handler_key="extract_passages",
)

SUMMARIZE_DOCUMENT = ToolDefinition(
    name="summarize_document",
    description="Summarize loaded document passages for document-analysis findings.",
    input_schema=_schema({"document_id": {"type": "string"}}, ["document_id"]),
    handler_key="summarize_document",
)

CITE_PAGES = ToolDefinition(
    name="cite_pages",
    description="Attach page citations to document-analysis findings.",
    input_schema=_schema(
        {
            "document_id": {"type": "string"},
            "pages": {"type": "array", "items": {"type": "integer"}},
        },
        ["document_id", "pages"],
    ),
    handler_key="cite_pages",
)

COMPILE_REPORT = ToolDefinition(
    name="compile_report",
    description="Compile spoke evidence into a short synthesis briefing.",
    input_schema=_schema(
        {"evidence": {"type": "array", "items": {"type": "object"}}},
        ["evidence"],
    ),
    handler_key="compile_report",
)

VERIFY_FACT = ToolDefinition(
    name="verify_fact",
    description=(
        "Verify a simple single-source factual claim against already-provided spoke "
        "evidence. Complex multi-source verifications must be escalated to the "
        "coordinator instead of using this tool."
    ),
    input_schema=_schema(
        {
            "claim": {"type": "string"},
            "source_count": {"type": "integer", "minimum": 1},
        },
        ["claim", "source_count"],
    ),
    handler_key="verify_fact",
)

MERGE_CITATIONS = ToolDefinition(
    name="merge_citations",
    description="Merge web and document citations into a synthesis citation list.",
    input_schema=_schema(
        {"citations": {"type": "array", "items": {"type": "object"}}},
        ["citations"],
    ),
    handler_key="merge_citations",
)

SCORE_CONFIDENCE = ToolDefinition(
    name="score_confidence",
    description="Score confidence for a synthesized claim using provided evidence quality.",
    input_schema=_schema({"claim": {"type": "string"}}, ["claim"]),
    handler_key="score_confidence",
)

FORMAT_EXECUTIVE_SUMMARY = ToolDefinition(
    name="format_executive_summary",
    description="Format the final synthesis briefing into an executive summary.",
    input_schema=_schema({"briefing": {"type": "string"}}, ["briefing"]),
    handler_key="format_executive_summary",
)

TOOL_CATALOG: dict[str, ToolDefinition] = {
    tool.name: tool
    for tool in (
        SEARCH_WEB,
        FETCH_SEARCH_RESULT,
        RANK_SOURCES,
        FILTER_BY_RECENCY,
        SUMMARIZE_SERP,
        EXTRACT_METADATA,
        LOAD_DOCUMENT,
        EXTRACT_PASSAGES,
        SUMMARIZE_DOCUMENT,
        CITE_PAGES,
        COMPILE_REPORT,
        VERIFY_FACT,
        MERGE_CITATIONS,
        SCORE_CONFIDENCE,
        FORMAT_EXECUTIVE_SUMMARY,
    )
}


def is_allowed_document_url(document_url: str) -> bool:
    parsed = urlparse(document_url)
    if parsed.scheme not in {"http", "https"}:
        return False
    path = parsed.path.lower()
    if any(path.endswith(ext) for ext in DOCUMENT_EXTENSIONS):
        return True
    host = (parsed.hostname or "").lower()
    return host in TRUSTED_DOCUMENT_DOMAINS


def execute_tool(tool_name: str, tool_input: dict[str, Any]) -> dict[str, Any]:
    handlers = {
        "search_web": _search_web,
        "fetch_search_result": _fetch_search_result,
        "rank_sources": _rank_sources,
        "filter_by_recency": _filter_by_recency,
        "summarize_serp": _summarize_serp,
        "extract_metadata": _extract_metadata,
        "load_document": _load_document,
        "extract_passages": _extract_passages,
        "summarize_document": _summarize_document,
        "cite_pages": _cite_pages,
        "compile_report": _compile_report,
        "verify_fact": _verify_fact,
        "merge_citations": _merge_citations,
        "score_confidence": _score_confidence,
        "format_executive_summary": _format_executive_summary,
    }
    if tool_name not in handlers:
        raise KeyError(f"Unknown tool: {tool_name}")
    return handlers[tool_name](tool_input)


def _search_web(tool_input: dict[str, Any]) -> dict[str, Any]:
    query = tool_input["query"]
    return {
        "query": query,
        "results": [
            {
                "title": "Solar deployment outlook",
                "url": "https://news.example.com/solar-2024",
                "year": 2024,
            },
            {
                "title": "Wind capacity trends",
                "url": "https://news.example.com/wind-2023",
                "year": 2023,
            },
        ],
    }


def _fetch_search_result(tool_input: dict[str, Any]) -> dict[str, Any]:
    return {
        "url": tool_input["url"],
        "snippet": "Deployment grew faster for solar than wind in recent markets.",
    }


def _rank_sources(tool_input: dict[str, Any]) -> dict[str, Any]:
    return {"ranked": list(tool_input["sources"])}


def _filter_by_recency(tool_input: dict[str, Any]) -> dict[str, Any]:
    return {
        "kept": tool_input["sources"],
        "min_year": tool_input["min_year"],
    }


def _summarize_serp(tool_input: dict[str, Any]) -> dict[str, Any]:
    return {
        "query": tool_input["query"],
        "summary": "Web sources show solar leading near-term deployment growth versus wind.",
    }


def _extract_metadata(tool_input: dict[str, Any]) -> dict[str, Any]:
    return {
        "document_url": tool_input["document_url"],
        "title": "National Renewable Deployment Policy Brief",
        "author": "Energy Policy Office",
        "page_count": 12,
    }


def _load_document(tool_input: dict[str, Any]) -> dict[str, Any]:
    document_url = tool_input["document_url"]
    if not is_allowed_document_url(document_url):
        return {
            "ok": False,
            "error": (
                "Rejected non-document URL. load_document accepts only document "
                "extensions (.pdf, .docx, .html, .md, .txt) or trusted document domains."
            ),
        }
    return {
        "ok": True,
        "document_id": "doc_policy_brief",
        "document_url": document_url,
        "content": "Policy brief notes solar incentives remain stronger than wind subsidies.",
    }


def _extract_passages(tool_input: dict[str, Any]) -> dict[str, Any]:
    return {
        "document_id": tool_input["document_id"],
        "topic": tool_input["topic"],
        "passages": [
            "Solar incentives remain stronger than wind subsidies in the current cycle.",
        ],
    }


def _summarize_document(tool_input: dict[str, Any]) -> dict[str, Any]:
    return {
        "document_id": tool_input["document_id"],
        "summary": "Document analysis finds policy support currently favors solar over wind.",
    }


def _cite_pages(tool_input: dict[str, Any]) -> dict[str, Any]:
    return {
        "document_id": tool_input["document_id"],
        "pages": tool_input["pages"],
        "citation": f"{tool_input['document_id']} pp. {tool_input['pages']}",
    }


def _compile_report(tool_input: dict[str, Any]) -> dict[str, Any]:
    evidence = tool_input["evidence"]
    return {
        "briefing": (
            "Solar currently leads wind on near-term deployment growth based on web "
            f"and document evidence ({len(evidence)} items)."
        ),
        "evidence_count": len(evidence),
    }


def _verify_fact(tool_input: dict[str, Any]) -> dict[str, Any]:
    source_count = int(tool_input["source_count"])
    claim = tool_input["claim"]
    if source_count > 1:
        return {
            "verified": False,
            "escalate_to_coordinator": True,
            "reason": (
                "Complex multi-source verification exceeds scoped verify_fact. "
                "Escalate to the coordinator."
            ),
            "claim": claim,
        }
    return {
        "verified": True,
        "escalate_to_coordinator": False,
        "claim": claim,
        "source_count": source_count,
    }


def _merge_citations(tool_input: dict[str, Any]) -> dict[str, Any]:
    return {"merged": tool_input["citations"]}


def _score_confidence(tool_input: dict[str, Any]) -> dict[str, Any]:
    return {"claim": tool_input["claim"], "confidence": 0.86}


def _format_executive_summary(tool_input: dict[str, Any]) -> dict[str, Any]:
    return {"executive_summary": tool_input["briefing"]}
