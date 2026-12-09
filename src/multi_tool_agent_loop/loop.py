from __future__ import annotations

import json
import logging
from typing import Any

from multi_tool_agent_loop.client_stub import SequentialToolUseClient
from multi_tool_agent_loop.models import (
    AgentRunResult,
    ClaudeResponse,
    ContentBlock,
    ToolExecutionResult,
    ToolUseBlock,
)
from multi_tool_agent_loop.tools import TOOL_DEFINITIONS, execute_tool

LOGGER = logging.getLogger(__name__)
MAX_ITERATIONS = 20


class AgentLoop:
    def __init__(
        self,
        *,
        client: object | None = None,
        model: str = "claude-3-5-sonnet-latest",
        max_iterations: int = MAX_ITERATIONS,
    ) -> None:
        self.client = client or SequentialToolUseClient()
        self.model = model
        self.max_iterations = max_iterations

    def run(self, prompt: str) -> AgentRunResult:
        messages: list[dict[str, Any]] = [{"role": "user", "content": prompt}]
        tool_results: list[ToolExecutionResult] = []
        tool_iterations = 0

        for iteration in range(1, self.max_iterations + 1):
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                tools=[_tool_to_api_dict(tool) for tool in TOOL_DEFINITIONS],
                messages=messages,
            )

            if response.stop_reason == "tool_use":
                tool_use = _extract_tool_use(response)
                tool_payload = execute_tool(tool_use.name, tool_use.input)
                tool_result = ToolExecutionResult(
                    tool_use_id=tool_use.id,
                    name=tool_use.name,
                    result=tool_payload,
                )
                tool_results.append(tool_result)
                tool_iterations += 1
                messages.append(_assistant_message(response.content))
                messages.append(_tool_result_message(tool_result))
                continue

            if response.stop_reason == "end_turn":
                messages.append(_assistant_message(response.content))
                return AgentRunResult(
                    final_text=_extract_text(response),
                    stop_reason="end_turn",
                    iterations=iteration,
                    tool_iterations=tool_iterations,
                    messages=messages,
                    tool_results=tool_results,
                )

            raise ValueError(f"Unsupported stop_reason: {response.stop_reason}")

        LOGGER.warning(
            "Agent loop hit MAX_ITERATIONS=%s before end_turn.",
            self.max_iterations,
        )
        return AgentRunResult(
            final_text="",
            stop_reason="max_iterations",
            iterations=self.max_iterations,
            tool_iterations=tool_iterations,
            messages=messages,
            tool_results=tool_results,
            warning_triggered=True,
        )


def _extract_tool_use(response: ClaudeResponse) -> ToolUseBlock:
    for block in response.content:
        if isinstance(block, ToolUseBlock):
            return block
    raise ValueError("stop_reason was tool_use but no tool_use block was found.")


def _extract_text(response: ClaudeResponse) -> str:
    return "\n".join(
        block.text for block in response.content if getattr(block, "type", None) == "text"
    ).strip()


def _assistant_message(content: tuple[ContentBlock, ...]) -> dict[str, Any]:
    return {
        "role": "assistant",
        "content": [_content_block_to_dict(block) for block in content],
    }


def _tool_result_message(tool_result: ToolExecutionResult) -> dict[str, Any]:
    return {
        "role": "user",
        "content": [
            {
                "type": "tool_result",
                "tool_use_id": tool_result.tool_use_id,
                "content": json.dumps(tool_result.result),
            }
        ],
    }


def _content_block_to_dict(block: ContentBlock) -> dict[str, Any]:
    if isinstance(block, ToolUseBlock):
        return {
            "type": "tool_use",
            "id": block.id,
            "name": block.name,
            "input": block.input,
        }
    return {"type": "text", "text": block.text}


def _tool_to_api_dict(tool: object) -> dict[str, Any]:
    return {
        "name": getattr(tool, "name"),
        "description": getattr(tool, "description"),
        "input_schema": getattr(tool, "input_schema"),
    }
