from __future__ import annotations

from spoke_tool_assignment.agents import (
    AGENT_CONFIGS,
    ANTI_PATTERN_TOOL_COUNT,
    DOCUMENT_ANALYSIS_AGENT,
    SYNTHESIS_AGENT,
    WEB_SEARCH_AGENT,
)
from spoke_tool_assignment.coordinator import ToolDistributionCoordinator
from spoke_tool_assignment.models import AgentRole


def main() -> None:
    print("# Spoke Tool Assignment Demo")
    print()
    print("## Agent Tool Distribution")
    print("| Agent | Tools | Count |")
    print("| --- | --- | ---: |")
    for agent in (WEB_SEARCH_AGENT, DOCUMENT_ANALYSIS_AGENT, SYNTHESIS_AGENT):
        print(
            f"| {agent.role.value} | {', '.join(agent.tool_names)} | {len(agent.tool_names)} |"
        )
    print()
    print(
        f"Anti-pattern contrast: one overloaded agent would hold "
        f"{ANTI_PATTERN_TOOL_COUNT} tools across all roles."
    )
    print(
        "Scoped cross-role tool: synthesis owns verify_fact for simple single-source "
        "lookups only."
    )
    print(
        "Document analysis first tool_choice: "
        f"{DOCUMENT_ANALYSIS_AGENT.first_tool_choice}"
    )

    result = ToolDistributionCoordinator().run()
    print()
    print("## End-to-End Call Log")
    for call in result.call_log:
        choice = call.tool_choice
        print(
            f"- {call.agent.value}: {call.tool_name} "
            f"(tool_choice={choice}, allowed={call.allowed}, misuse={call.misuse})"
        )

    print()
    print(f"Agents used: {[role.value for role in result.agents_used]}")
    print(f"Cross-role misuse count: {result.cross_role_misuse_count}")
    print(f"Briefing: {result.briefing}")

    # Keep assignment map available for inspection in the demo process.
    assert set(AGENT_CONFIGS) == {
        AgentRole.WEB_SEARCH,
        AgentRole.DOCUMENT_ANALYSIS,
        AgentRole.SYNTHESIS,
    }


if __name__ == "__main__":
    main()
