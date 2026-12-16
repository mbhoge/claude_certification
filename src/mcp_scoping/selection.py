from __future__ import annotations

from mcp_scoping.models import ToolDefinition, ToolSelectionResult
from mcp_scoping.tools import ALL_TOOLS, sentence_count


def score_tool(tool: ToolDefinition, query: str) -> float:
    score = 0.0
    lowered = query.lower()
    description = tool.description.lower()

    # Rich descriptions outcompete sparse built-ins.
    score += min(sentence_count(tool.description), 5) * 1.5

    if tool.source == "mcp":
        score += 2.0

    if "semantic" in lowered or "meaning" in lowered or "intent" in lowered:
        if "semantic" in description or "intent" in description:
            score += 5.0
        if tool.name == "Grep":
            score -= 4.0

    if "schema" in lowered or "table" in lowered or "column" in lowered:
        if "schema" in description or "table" in description:
            score += 5.0

    if tool.name.lower() in lowered:
        score += 1.0

    return score


def select_tool(
    query: str, tools: tuple[ToolDefinition, ...] = ALL_TOOLS
) -> ToolSelectionResult:
    ranked = sorted(
        ((score_tool(tool, query), tool) for tool in tools),
        key=lambda item: item[0],
        reverse=True,
    )
    best_score, best_tool = ranked[0]
    reason = (
        f"Selected {best_tool.name} with score {best_score:.1f} because richer "
        f"MCP descriptions and semantic cues outrank sparse built-ins."
    )
    return ToolSelectionResult(
        query=query,
        selected_tool=best_tool.name,
        candidates=tuple(tool.name for _, tool in ranked),
        reason=reason,
    )
