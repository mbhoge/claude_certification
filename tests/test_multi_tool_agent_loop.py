from __future__ import annotations

import logging

from multi_tool_agent_loop.client_stub import (
    NeverEndingToolUseClient,
    SequentialToolUseClient,
)
from multi_tool_agent_loop.loop import AgentLoop
from multi_tool_agent_loop.tools import (
    CALCULATOR_TOOL,
    WEB_SEARCH_STUB_TOOL,
    calculator,
    web_search_stub,
)


def test_tool_schemas_expose_expected_fields() -> None:
    assert CALCULATOR_TOOL.input_schema["required"] == ["expression"]
    assert set(CALCULATOR_TOOL.input_schema["properties"]) == {"expression"}
    assert WEB_SEARCH_STUB_TOOL.input_schema["required"] == ["query"]
    assert set(WEB_SEARCH_STUB_TOOL.input_schema["properties"]) == {"query"}


def test_tools_execute_deterministically() -> None:
    assert calculator(expression="42 * 2") == {"expression": "42 * 2", "result": 84}
    search_result = web_search_stub(query="reference value")

    assert search_result["results"][0]["value"] == 42


def test_loop_handles_sequential_tool_use_before_end_turn() -> None:
    client = SequentialToolUseClient()
    result = AgentLoop(client=client).run("Search and calculate.")

    assert result.stop_reason == "end_turn"
    assert result.iterations == 3
    assert result.tool_iterations == 2
    assert [tool.name for tool in result.tool_results] == [
        "web_search_stub",
        "calculator",
    ]
    assert "84" in result.final_text


def test_loop_appends_assistant_and_tool_result_messages() -> None:
    result = AgentLoop(client=SequentialToolUseClient()).run("Search and calculate.")
    assistant_messages = [
        message for message in result.messages if message["role"] == "assistant"
    ]
    tool_result_messages = [
        message
        for message in result.messages
        if message["role"] == "user"
        and isinstance(message["content"], list)
        and message["content"][0]["type"] == "tool_result"
    ]

    assert len(assistant_messages) == 3
    assert len(tool_result_messages) == 2
    assert tool_result_messages[0]["content"][0]["tool_use_id"] == "toolu_search_1"
    assert tool_result_messages[1]["content"][0]["tool_use_id"] == "toolu_calc_1"


def test_loop_uses_safety_cap_as_fallback(caplog) -> None:
    caplog.set_level(logging.WARNING)

    result = AgentLoop(
        client=NeverEndingToolUseClient(),
        max_iterations=3,
    ).run("Loop forever.")

    assert result.stop_reason == "max_iterations"
    assert result.warning_triggered
    assert result.iterations == 3
    assert result.tool_iterations == 3
    assert "MAX_ITERATIONS=3" in caplog.text
