# MCP Structured Errors Documentation

The `mcp_structured_errors` exercise models MCP-style tool error responses for a customer lookup tool. It shows how structured metadata prevents wasted retries, wrong escalations, and confusion between successful empty results and real access failures.

## Purpose

This exercise teaches the CCAR-F Domain 2 tool-design pattern:

- every tool error needs a category and retryability signal
- transient errors are retryable with backoff
- validation errors require input repair
- business and permission errors are not fixed by blind retries
- a successful empty result is not an error

## Process Flow

```mermaid
flowchart TD
    agentLoop["ErrorAwareAgentLoop"] --> toolCall["customer_lookup"]
    toolCall --> mockDb["Mock customer database"]
    toolCall --> responseType{"Response type"}
    responseType --> success["Success with customers"]
    responseType --> empty["Success with resultCount 0"]
    responseType --> errorResponse["Structured error metadata"]
    errorResponse --> category{"errorCategory"}
    category --> retry["transient: retry with backoff"]
    category --> fixInput["validation: fix input"]
    category --> escalate["business: escalate"]
    category --> credentials["permission: request credentials"]
```

## Module Map

| File | Responsibility |
| --- | --- |
| `src/mcp_structured_errors/models.py` | Dataclass contracts for MCP-style tool definitions, customers, loop attempts, and recovery results. |
| `src/mcp_structured_errors/database.py` | Mock customer database plus known empty-result IDs. |
| `src/mcp_structured_errors/errors.py` | Builders for transient, validation, business, permission, and retryable access-failure errors. |
| `src/mcp_structured_errors/tool.py` | `customer_lookup` tool schema and handler with `failure_mode`. |
| `src/mcp_structured_errors/agent_loop.py` | Error-aware recovery loop that branches on structured metadata. |
| `src/mcp_structured_errors/demo.py` | Runnable demo for direct tool responses and agent recovery behavior. |
| `tests/test_mcp_structured_errors.py` | Focused tests for schema, structured error metadata, empty results, access failures, and loop branching. |

## Error Taxonomy

Every error response has `isError: true` and an `error` object with exactly three fields: `errorCategory`, `isRetryable`, and `description`.

| Failure mode | Category | Retryable | Agent behavior |
| --- | --- | --- | --- |
| `timeout` | `transient` | `true` | Retry with increasing backoff. |
| `invalid_id` | `validation` | `false` | Reformat the customer ID, then retry once with fixed input. |
| `refund_limit` | `business` | `false` | Escalate to a human reviewer; do not retry. |
| `access_denied` | `permission` | `false` | Request elevated credentials; do not retry the denied call. |

Example:

```json
{
  "isError": true,
  "error": {
    "errorCategory": "business",
    "isRetryable": false,
    "description": "Refund exceeds the policy limit. Escalate to a human reviewer; do not retry."
  }
}
```

## Empty Result vs Access Failure

| Scenario | Shape | Meaning |
| --- | --- | --- |
| Valid empty result | `isError: false`, `resultCount: 0`, `customers: []` | The query succeeded and found no matching customers. |
| Access failure | `isError: true`, `errorCategory: transient`, `isRetryable: true` | The lookup service failed temporarily and should be retried. |

The agent loop stops on a valid empty result. It retries only the transient access failure.

## Run Commands

From the repository root:

```bash
PYTHONPATH=src ../.venv/bin/python -m mcp_structured_errors.demo
```

Run focused tests:

```bash
../.venv/bin/python -m pytest tests/test_mcp_structured_errors.py
```

## Failure Diagnostics

| Symptom | Likely root cause | Fix |
| --- | --- | --- |
| Agent retries a policy violation | Business errors are missing `isRetryable: false`. | Return `errorCategory: business` with `isRetryable: false`. |
| Agent escalates a timeout immediately | Transient errors are not labeled retryable. | Return `errorCategory: transient` with `isRetryable: true`. |
| Agent retries an empty query | Empty result is incorrectly shaped as an error. | Return `isError: false` and `resultCount: 0`. |
| Agent cannot fix malformed input | Validation errors lack recovery guidance. | Include a clear description telling the agent to reformat input. |
| Permission failure is treated like no data | Access denial is shaped like empty success. | Return `isError: true`, `errorCategory: permission`, and ask for credentials. |
