from __future__ import annotations

from typing import Any

from multi_tool_agent_loop.models import ClaudeResponse, TextBlock, ToolUseBlock


class SequentialToolUseMessages:
    """Claude-style messages API stub for deterministic offline tests."""

    def __init__(self) -> None:
        self.create_calls = 0

    def create(
        self,
        *,
        model: str,
        max_tokens: int,
        tools: list[dict[str, Any]],
        messages: list[dict[str, Any]],
    ) -> ClaudeResponse:
        self.create_calls += 1
        tool_results = _tool_result_messages(messages)

        if not tool_results:
            return ClaudeResponse(
                stop_reason="tool_use",
                content=(
                    TextBlock(type="text", text="I will search for the reference value."),
                    ToolUseBlock(
                        type="tool_use",
                        id="toolu_search_1",
                        name="web_search_stub",
                        input={"query": "reference value for multi tool loop exercise"},
                    ),
                ),
            )

        if len(tool_results) == 1:
            return ClaudeResponse(
                stop_reason="tool_use",
                content=(
                    TextBlock(type="text", text="I found the value 42 and will double it."),
                    ToolUseBlock(
                        type="tool_use",
                        id="toolu_calc_1",
                        name="calculator",
                        input={"expression": "42 * 2"},
                    ),
                ),
            )

        return ClaudeResponse(
            stop_reason="end_turn",
            content=(
                TextBlock(
                    type="text",
                    text="The mock search returned 42. Calculating 42 * 2 gives 84.",
                ),
            ),
        )


class SequentialToolUseClient:
    def __init__(self) -> None:
        self.messages = SequentialToolUseMessages()


class NeverEndingToolUseMessages:
    """Stub used to prove the safety cap logs a warning."""

    def __init__(self) -> None:
        self.create_calls = 0

    def create(
        self,
        *,
        model: str,
        max_tokens: int,
        tools: list[dict[str, Any]],
        messages: list[dict[str, Any]],
    ) -> ClaudeResponse:
        self.create_calls += 1
        return ClaudeResponse(
            stop_reason="tool_use",
            content=(
                ToolUseBlock(
                    type="tool_use",
                    id=f"toolu_loop_{self.create_calls}",
                    name="calculator",
                    input={"expression": "1 + 1"},
                ),
            ),
        )


class NeverEndingToolUseClient:
    def __init__(self) -> None:
        self.messages = NeverEndingToolUseMessages()


def _tool_result_messages(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    tool_results: list[dict[str, Any]] = []
    for message in messages:
        content = message.get("content", [])
        if isinstance(content, list):
            tool_results.extend(
                block
                for block in content
                if isinstance(block, dict) and block.get("type") == "tool_result"
            )
    return tool_results
