# Programmatic FinOps Gate Documentation

The `programmatic_finops` exercise models a customer support financial workflow where prompt instructions are not enough. The refund tool is protected by a deterministic prerequisite gate that requires customer verification in the current session before `process_refund` can execute.

## Purpose

This exercise teaches the CCAR-F financial-operations pattern:

- define financial tools with explicit JSON Schema inputs
- record verified customer identity in session state
- block refunds programmatically until verification has happened
- prove the gate works even when the agent tries to skip verification
- create complete human handoff summaries for unresolved multi-concern requests

## Process Flow

```mermaid
flowchart TD
    userRequest["Support request"] --> agent["SupportAgent"]
    agent --> directRefund["Attempt process_refund"]
    directRefund --> gate["PrerequisiteGate.assert_can_refund"]
    gate -->|"not verified"| blocked["Blocked refund result"]
    blocked --> verify["get_customer"]
    verify --> sessionState["SessionState verified_customer_id"]
    sessionState --> retryRefund["Retry process_refund"]
    retryRefund --> processed["Refund processed"]
    agent --> multiConcern["Multi-concern request"]
    multiConcern --> orderLookup["lookup_order"]
    orderLookup --> handoff["build_handoff"]
    handoff --> validate["validate_multi_concern_handoff"]
    validate --> humanSummary["Self-contained human summary"]
```

## Module Map

| File | Responsibility |
| --- | --- |
| `src/programmatic_finops/models.py` | Dataclass contracts for customer, order, session state, refund results, concerns, and handoff summary. |
| `src/programmatic_finops/tools.py` | Tool definitions with JSON Schema `input_schema` plus deterministic offline handlers. |
| `src/programmatic_finops/gate.py` | Session-level prerequisite gate for refund operations. |
| `src/programmatic_finops/handoff.py` | Five-field handoff builder and multi-concern coverage validator. |
| `src/programmatic_finops/agent.py` | Offline support agent scenarios for bypass blocking and multi-concern handoff. |
| `src/programmatic_finops/demo.py` | Runnable demo for both scenarios. |
| `tests/test_programmatic_finops.py` | Focused tests for schemas, gate behavior, successful retry, and handoff completeness. |

## Tool Contracts

| Tool | Required inputs | Guardrail behavior |
| --- | --- | --- |
| `get_customer` | `name` or `email` | Returns customer ID and verification status; records verified customer in session state. |
| `lookup_order` | `order_id` | Returns order details and records the order as seen in session state. |
| `process_refund` | `customer_id`, `amount` | Calls `PrerequisiteGate.assert_can_refund()` before processing. |

## Gate Rule

`process_refund` succeeds only when:

1. `get_customer` has returned a verified customer in the current session.
2. The refund `customer_id` matches the verified customer ID in session state.

If either condition fails, the tool returns a blocked refund result. This check is programmatic and cannot be bypassed by prompt wording.

## Handoff Requirements

`HandoffSummary` requires all five exam fields:

| Field | Requirement |
| --- | --- |
| `customer_id` | Verified or known customer ID. |
| `conversation_summary` | Self-contained summary because the human does not receive the transcript. |
| `root_cause_analysis` | Specific explanation of the unresolved issue. |
| `refund_amount` | Numeric amount, zero or greater. |
| `recommended_action` | Concrete next step for the human agent. |

For multi-concern requests, the handoff must cover:

- return
- billing dispute
- account update

## Run Commands

From the repository root:

```bash
PYTHONPATH=src ../.venv/bin/python -m programmatic_finops.demo
```

Run focused tests:

```bash
../.venv/bin/python -m pytest tests/test_programmatic_finops.py
```

## Expected Demo Behavior

The demo shows:

1. A direct refund attempt is blocked with `Refund blocked: customer verification required via get_customer.`
2. `get_customer` verifies `cus_1001`.
3. Retrying `process_refund` succeeds.
4. A multi-concern handoff includes return, billing dispute, and account update details.
5. Handoff validation returns no errors.

## Failure Diagnostics

| Symptom | Likely root cause | Fix |
| --- | --- | --- |
| Refund succeeds before verification | Gate is not called by `process_refund`. | Call `assert_can_refund()` inside the refund handler. |
| Refund succeeds for a different customer | Gate checks only verification status, not ID match. | Compare requested customer ID to session verified customer ID. |
| Handoff is vague | Fields are empty or placeholders. | Enforce non-empty, non-placeholder `HandoffSummary` fields. |
| Multi-concern request omits account update | Concern decomposition is incomplete. | Validate that all required concern types are present. |
| Agent relies on prompt instruction for refunds | Prompt guidance is not deterministic. | Move enforcement into the tool handler or gate. |

