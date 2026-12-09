# Multi-Tool Agent Loop Documentation

The `multi_tool_agent_loop` exercise models the core Claude API agentic loop. It registers two tools, sends messages to a Claude-style client, inspects `response.stop_reason` each iteration, executes requested tools, appends tool results to conversation history, and stops when Claude returns `end_turn`.

## Purpose

This exercise teaches the CCAR-F agentic-loop pattern:

- register multiple tools with JSON Schema inputs
- let Claude choose tools based on context
- use `stop_reason` instead of natural language parsing
- append assistant tool-use responses and user `tool_result` messages
- continue through multiple sequential tool calls
- keep `MAX_ITERATIONS = 20` as a safety fallback only

## Process Flow

```mermaid
flowchart TD
    userPrompt["User prompt"] --> loop["AgentLoop.run"]
    loop --> create["client.messages.create"]
    create --> stopReason{"response.stop_reason"}
    stopReason -->|"tool_use"| extract["Extract ToolUseBlock"]
    extract --> execute["execute_tool"]
    execute --> appendAssistant["Append assistant message"]
    appendAssistant --> appendResult["Append user tool_result"]
    appendResult --> loop
    stopReason -->|"end_turn"| finalText["Extract final text"]
    stopReason -->|"max_iterations"| warning["Log warning"]
```

## Module Map

| File | Responsibility |
| --- | --- |
| `src/multi_tool_agent_loop/models.py` | Dataclass contracts for tools, Claude-style response blocks, tool results, and run results. |
| `src/multi_tool_agent_loop/tools.py` | Calculator and web-search-stub tool definitions and handlers. |
| `src/multi_tool_agent_loop/client_stub.py` | Deterministic Claude-style clients for offline sequential and cap-warning tests. |
| `src/multi_tool_agent_loop/loop.py` | Agent loop, `stop_reason` handling, tool execution, history updates, and safety cap. |
| `src/multi_tool_agent_loop/demo.py` | Runnable demo showing search, calculate, then final answer. |
| `tests/test_multi_tool_agent_loop.py` | Focused tests for schemas, loop behavior, history updates, and cap warnings. |

## Tool Schemas

| Tool | Required input | Output |
| --- | --- | --- |
| `calculator` | `expression` | `{expression, result}` |
| `web_search_stub` | `query` | `{query, results}` with a deterministic mock result containing value `42` |

Both tools include `name`, `description`, and JSON Schema `input_schema`.

## Stop Reason Rules

| `stop_reason` | Loop behavior |
| --- | --- |
| `tool_use` | Extract the tool-use block, run the matching tool, append the assistant message, append a user `tool_result`, then continue. |
| `end_turn` | Extract final text and return `AgentRunResult`. |
| safety cap reached | Log a warning and return `stop_reason=\"max_iterations\"`. |

The loop does not parse natural language text to decide completion. `stop_reason` is the deterministic control signal.

## Conversation History Pattern

For each tool-use iteration, the loop appends:

1. The assistant message containing the original `tool_use` block.
2. A user message containing:

```json
{
  "type": "tool_result",
  "tool_use_id": "toolu_search_1",
  "content": "{\"query\": \"...\", \"results\": [...]}"
}
```

This lets Claude reason over the tool result on the next `messages.create()` call.

## Sequential Tool Scenario

The default stub models this sequence:

1. Claude requests `web_search_stub`.
2. The loop executes the search and appends the result.
3. Claude requests `calculator` using the found value.
4. The loop executes the calculation and appends the result.
5. Claude returns final text with `end_turn`.

Expected demo final answer: the mock search returned `42`, and `42 * 2` gives `84`.

## Run Commands

From the repository root:

```bash
PYTHONPATH=src ../.venv/bin/python -m multi_tool_agent_loop.demo
```

Run focused tests:

```bash
../.venv/bin/python -m pytest tests/test_multi_tool_agent_loop.py
```

## Failure Diagnostics

| Symptom | Likely root cause | Fix |
| --- | --- | --- |
| Loop stops after first tool call | It treats any assistant content as final. | Continue when `stop_reason == \"tool_use\"`. |
| Claude cannot use a tool | Tool schema is missing or malformed. | Register `name`, `description`, and `input_schema`. |
| Claude repeats the same tool | Tool result was not appended to history. | Append assistant tool-use and user `tool_result` messages. |
| Loop exits only because cap is reached | Cap is being used as primary control. | Stop on `end_turn`; keep cap as fallback only. |
| Tool execution runs unsafe code | Calculator accepts arbitrary Python. | Restrict evaluation to numeric AST expressions. |

