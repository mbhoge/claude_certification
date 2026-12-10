# Agent SDK Hooks Documentation

The `agent_sdk_hooks` exercise models Agent SDK-style hooks for data normalization and deterministic policy enforcement. It uses Python dataclasses and offline tool handlers to show where `PostToolUse` and `PreToolUse` belong in the tool lifecycle.

## Purpose

This exercise teaches two CCAR-F hook patterns:

- `PostToolUse` normalizes mixed tool outputs after execution and before the model reads them.
- `PreToolUse` blocks risky actions before execution, so denied financial operations never run.

## Process Flow

```mermaid
flowchart TD
    userQuery["User query"] --> agent["HooksAgent.run_tool"]
    agent --> preHook["run_pre_tool_use"]
    preHook -->|"deny"| denied["ToolRunResult executed=false"]
    preHook -->|"allow"| execute["execute_tool"]
    execute --> count["record_execution"]
    count --> postHook["run_post_tool_use"]
    postHook --> normalize["Normalize mixed formats"]
    postHook --> aml["Record AML pass"]
    normalize --> modelOutput["model_output"]
    aml --> modelOutput
```

## Module Map

| File | Responsibility |
| --- | --- |
| `src/agent_sdk_hooks/models.py` | Dataclass contracts for tools, hook outputs, session state, and execution results. |
| `src/agent_sdk_hooks/tools.py` | Six MCP-style tool definitions and deterministic tool handlers. |
| `src/agent_sdk_hooks/hooks.py` | PreToolUse policy hooks and PostToolUse normalization/session hooks. |
| `src/agent_sdk_hooks/agent.py` | Offline agent wrapper that runs every tool through the hook pipeline. |
| `src/agent_sdk_hooks/demo.py` | Runnable demo for normalization, refund denial, AML denial, AML pass, and transfer success. |
| `tests/test_agent_sdk_hooks.py` | Focused tests for raw formats, normalized outputs, policy denials, AML gating, and execution counts. |

## Tool Set

| Tool | Purpose | Raw format or policy |
| --- | --- | --- |
| `tool_a` | Business record | Unix timestamp plus numeric status code. |
| `tool_b` | Business record | ISO date plus English status. |
| `tool_c` | Business record | `DD/MM/YYYY` date plus single-character status. |
| `process_refund` | Financial action | Denied by PreToolUse when amount is above 500. |
| `aml_check` | Compliance check | PostToolUse records session AML pass state. |
| `transfer_funds` | Regulated action | Denied by PreToolUse until AML has passed. |

Each tool definition includes `name`, `description`, and JSON Schema `input_schema`.

## Normalization Rules

`PostToolUse` rewrites model-facing outputs for `tool_a`, `tool_b`, and `tool_c`.

| Raw field | Examples | Normalized output |
| --- | --- | --- |
| Epoch seconds | `1735689600` | `2025-01-01` |
| ISO date | `2025-01-01` | `2025-01-01` |
| `DD/MM/YYYY` | `01/01/2025` | `2025-01-01` |
| Numeric status | `1` | `processed` |
| Letter status | `P` | `pending` |
| English status | `processed` | `processed` |

The model sees only the normalized `model_output`, while tests can still inspect the raw tool output.

## Policy Hooks

| Hook | Tool | Rule | Result |
| --- | --- | --- | --- |
| PreToolUse | `process_refund` | Deny when `amount > 500` | Tool handler does not execute. |
| PreToolUse | `transfer_funds` | Deny until `session_state.aml_passed` is true | Tool handler does not execute. |
| PostToolUse | `aml_check` | If result status is `pass`, set `session_state.aml_passed` | Later transfers are allowed. |

Blocking must happen in PreToolUse. PostToolUse is too late for policy enforcement because the action has already run.

## Run Commands

From the repository root:

```bash
PYTHONPATH=src ../.venv/bin/python -m agent_sdk_hooks.demo
```

Run focused tests:

```bash
../.venv/bin/python -m pytest tests/test_agent_sdk_hooks.py
```

## Expected Demo Behavior

The demo shows:

1. Three mixed-format tools return consistent ISO dates and English statuses to the model.
2. A refund above 500 is denied before execution.
3. A transfer is denied before AML pass.
4. `aml_check` with a pass result records session state.
5. The same transfer succeeds after AML pass.

## Failure Diagnostics

| Symptom | Likely root cause | Fix |
| --- | --- | --- |
| Model sees three different date formats | PostToolUse normalization is missing. | Normalize after execution and return updated model output. |
| Refund tool runs then gets flagged | Blocking was implemented in PostToolUse. | Move refund cap enforcement to PreToolUse. |
| Transfer runs before AML | Session state is not checked in PreToolUse. | Deny transfer until AML pass is recorded. |
| AML pass does not unlock transfer | `aml_check` result is not recorded in session state. | Set `session_state.aml_passed` in PostToolUse. |
| Tests cannot prove tools were blocked | Execution counts are not tracked. | Record counts only after allowed execution. |

