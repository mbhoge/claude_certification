from __future__ import annotations

from spoke_tool_assignment.models import CoordinationResult
from spoke_tool_assignment.runtime import AgentRuntime

DEFAULT_QUERY = (
    "Compare solar and wind deployment trends using web sources and one policy PDF, "
    "then synthesize a short verified briefing."
)
DEFAULT_DOCUMENT_URL = "https://docs.example.com/renewable-policy.pdf"


class ToolDistributionCoordinator:
    def __init__(self, runtime: AgentRuntime | None = None) -> None:
        self.runtime = runtime or AgentRuntime()

    def run(
        self,
        query: str = DEFAULT_QUERY,
        document_url: str = DEFAULT_DOCUMENT_URL,
    ) -> CoordinationResult:
        web = self.runtime.run_web_search(query)
        docs = self.runtime.run_document_analysis(query, document_url)
        evidence = list(web.evidence) + list(docs.evidence)
        synthesis = self.runtime.run_synthesis(evidence)

        call_log = web.tool_calls + docs.tool_calls + synthesis.tool_calls
        misuse_count = sum(1 for call in call_log if call.misuse)
        briefing = ""
        for call in synthesis.tool_calls:
            if call.tool_name == "compile_report" and call.allowed:
                briefing = str(call.result.get("briefing", ""))
                break

        return CoordinationResult(
            query=query,
            agent_results=(web, docs, synthesis),
            call_log=call_log,
            briefing=briefing,
            cross_role_misuse_count=misuse_count,
        )
