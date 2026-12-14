from __future__ import annotations

from typing import Any

from spoke_tool_assignment.agents import AGENT_CONFIGS
from spoke_tool_assignment.models import (
    AgentConfig,
    AgentRole,
    AgentRunResult,
    ToolCallRecord,
    ToolChoiceMode,
)
from spoke_tool_assignment.tools import execute_tool


class AgentRuntime:
    def __init__(self, configs: dict[AgentRole, AgentConfig] | None = None) -> None:
        self.configs = configs or AGENT_CONFIGS

    def run_web_search(self, query: str) -> AgentRunResult:
        config = self.configs[AgentRole.WEB_SEARCH]
        planned = [
            ("search_web", {"query": query}),
            (
                "fetch_search_result",
                {"url": "https://news.example.com/solar-2024"},
            ),
            (
                "rank_sources",
                {
                    "sources": [
                        "https://news.example.com/solar-2024",
                        "https://news.example.com/wind-2023",
                    ]
                },
            ),
            (
                "filter_by_recency",
                {
                    "sources": [
                        "https://news.example.com/solar-2024",
                        "https://news.example.com/wind-2023",
                    ],
                    "min_year": 2023,
                },
            ),
            ("summarize_serp", {"query": query}),
        ]
        return self._run_planned(config, planned)

    def run_document_analysis(self, query: str, document_url: str) -> AgentRunResult:
        config = self.configs[AgentRole.DOCUMENT_ANALYSIS]
        planned = [
            ("extract_metadata", {"document_url": document_url}),
            ("load_document", {"document_url": document_url}),
            ("extract_passages", {"document_id": "doc_policy_brief", "topic": query}),
            ("summarize_document", {"document_id": "doc_policy_brief"}),
            ("cite_pages", {"document_id": "doc_policy_brief", "pages": [3, 4]}),
        ]
        return self._run_planned(config, planned)

    def run_synthesis(self, evidence: list[dict[str, Any]]) -> AgentRunResult:
        config = self.configs[AgentRole.SYNTHESIS]
        claim = "Solar leads wind on near-term deployment growth."
        planned = [
            ("compile_report", {"evidence": evidence}),
            ("verify_fact", {"claim": claim, "source_count": 1}),
            (
                "merge_citations",
                {
                    "citations": [
                        {"source": item.get("summary") or item.get("snippet") or item}
                        for item in evidence
                    ]
                },
            ),
            ("score_confidence", {"claim": claim}),
            (
                "format_executive_summary",
                {
                    "briefing": (
                        "Solar currently leads wind on near-term deployment growth based "
                        "on web and document evidence."
                    )
                },
            ),
        ]
        return self._run_planned(config, planned)

    def invoke(
        self,
        *,
        role: AgentRole,
        tool_name: str,
        tool_input: dict[str, Any],
        call_index: int,
    ) -> ToolCallRecord:
        config = self.configs[role]
        tool_choice = self._tool_choice_for_call(config, call_index)
        if tool_name not in config.tool_names:
            return ToolCallRecord(
                agent=role,
                tool_name=tool_name,
                tool_choice=tool_choice,
                input=tool_input,
                result={"error": f"Tool {tool_name} is outside the {role.value} tool set."},
                allowed=False,
                misuse=True,
            )

        if (
            call_index == 0
            and isinstance(config.first_tool_choice, dict)
            and config.first_tool_choice.get("type") == "tool"
            and tool_name != config.first_tool_choice.get("name")
        ):
            return ToolCallRecord(
                agent=role,
                tool_name=tool_name,
                tool_choice=tool_choice,
                input=tool_input,
                result={
                    "error": (
                        f"First {role.value} call must use forced tool "
                        f"{config.first_tool_choice['name']}."
                    )
                },
                allowed=False,
                misuse=True,
            )

        result = execute_tool(tool_name, tool_input)
        return ToolCallRecord(
            agent=role,
            tool_name=tool_name,
            tool_choice=tool_choice,
            input=tool_input,
            result=result,
            allowed=True,
            misuse=False,
        )

    def _run_planned(
        self, config: AgentConfig, planned: list[tuple[str, dict[str, Any]]]
    ) -> AgentRunResult:
        calls: list[ToolCallRecord] = []
        evidence: list[dict[str, Any]] = []
        for index, (tool_name, tool_input) in enumerate(planned):
            record = self.invoke(
                role=config.role,
                tool_name=tool_name,
                tool_input=tool_input,
                call_index=index,
            )
            calls.append(record)
            if record.allowed and isinstance(record.result, dict):
                evidence.append({"tool": tool_name, **record.result})
        return AgentRunResult(
            agent=config.role,
            tool_calls=tuple(calls),
            evidence=tuple(evidence),
        )

    def _tool_choice_for_call(
        self, config: AgentConfig, call_index: int
    ) -> ToolChoiceMode:
        if call_index == 0:
            return config.first_tool_choice
        return config.subsequent_tool_choice
