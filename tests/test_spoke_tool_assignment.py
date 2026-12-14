from __future__ import annotations

from spoke_tool_assignment.agents import (
    AGENT_CONFIGS,
    DOCUMENT_ANALYSIS_AGENT,
    SYNTHESIS_AGENT,
    WEB_SEARCH_AGENT,
)
from spoke_tool_assignment.coordinator import ToolDistributionCoordinator
from spoke_tool_assignment.models import AgentRole
from spoke_tool_assignment.runtime import AgentRuntime
from spoke_tool_assignment.tools import execute_tool, is_allowed_document_url


def test_each_agent_has_four_to_five_disjoint_tools() -> None:
    web = set(WEB_SEARCH_AGENT.tool_names)
    docs = set(DOCUMENT_ANALYSIS_AGENT.tool_names)
    synth = set(SYNTHESIS_AGENT.tool_names)

    assert 4 <= len(web) <= 5
    assert 4 <= len(docs) <= 5
    assert 4 <= len(synth) <= 5
    assert web.isdisjoint(docs)
    assert web.isdisjoint(synth)
    assert docs.isdisjoint(synth)
    assert set(AGENT_CONFIGS) == {
        AgentRole.WEB_SEARCH,
        AgentRole.DOCUMENT_ANALYSIS,
        AgentRole.SYNTHESIS,
    }


def test_synthesis_includes_scoped_verify_fact() -> None:
    assert "verify_fact" in SYNTHESIS_AGENT.tool_names
    verify = next(tool for tool in SYNTHESIS_AGENT.tools if tool.name == "verify_fact")
    assert "simple single-source" in verify.description
    assert "escalated to the coordinator" in verify.description
    assert "verify_fact" not in WEB_SEARCH_AGENT.tool_names
    assert "verify_fact" not in DOCUMENT_ANALYSIS_AGENT.tool_names


def test_document_analysis_forces_extract_metadata_then_auto() -> None:
    result = AgentRuntime().run_document_analysis(
        "solar vs wind",
        "https://docs.example.com/renewable-policy.pdf",
    )

    assert result.tool_calls[0].tool_name == "extract_metadata"
    assert result.tool_calls[0].tool_choice == {
        "type": "tool",
        "name": "extract_metadata",
    }
    assert all(call.tool_choice == "auto" for call in result.tool_calls[1:])
    assert result.tool_calls[0].allowed


def test_load_document_accepts_document_urls_and_rejects_others() -> None:
    assert is_allowed_document_url("https://docs.example.com/brief.pdf")
    assert is_allowed_document_url("https://policy.example.org/report")
    rejected = execute_tool(
        "load_document",
        {"document_url": "https://news.example.com/arbitrary-page"},
    )

    assert rejected["ok"] is False
    assert "Rejected non-document URL" in rejected["error"]
    accepted = execute_tool(
        "load_document",
        {"document_url": "https://docs.example.com/renewable-policy.pdf"},
    )
    assert accepted["ok"] is True


def test_verify_fact_escalates_multi_source_checks() -> None:
    simple = execute_tool(
        "verify_fact",
        {"claim": "Solar grew faster", "source_count": 1},
    )
    complex_check = execute_tool(
        "verify_fact",
        {"claim": "Solar grew faster across all regions", "source_count": 3},
    )

    assert simple["verified"] is True
    assert simple["escalate_to_coordinator"] is False
    assert complex_check["escalate_to_coordinator"] is True


def test_end_to_end_run_uses_all_agents_without_cross_role_misuse() -> None:
    result = ToolDistributionCoordinator().run()
    tools_by_agent = {
        agent_result.agent: agent_result.tools_used for agent_result in result.agent_results
    }

    assert set(result.agents_used) == {
        AgentRole.WEB_SEARCH,
        AgentRole.DOCUMENT_ANALYSIS,
        AgentRole.SYNTHESIS,
    }
    assert result.cross_role_misuse_count == 0
    assert "search_web" in tools_by_agent[AgentRole.WEB_SEARCH]
    assert tools_by_agent[AgentRole.DOCUMENT_ANALYSIS][0] == "extract_metadata"
    assert "load_document" in tools_by_agent[AgentRole.DOCUMENT_ANALYSIS]
    assert "compile_report" in tools_by_agent[AgentRole.SYNTHESIS]
    assert "verify_fact" in tools_by_agent[AgentRole.SYNTHESIS]
    assert "search_web" not in tools_by_agent[AgentRole.SYNTHESIS]
    assert "compile_report" not in tools_by_agent[AgentRole.WEB_SEARCH]


def test_runtime_blocks_cross_role_tool_invocation() -> None:
    blocked = AgentRuntime().invoke(
        role=AgentRole.SYNTHESIS,
        tool_name="search_web",
        tool_input={"query": "solar"},
        call_index=0,
    )

    assert blocked.allowed is False
    assert blocked.misuse is True
    assert "outside the synthesis tool set" in blocked.result["error"]
