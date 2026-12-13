from __future__ import annotations

import pytest

from mcp_structured_errors.agent_loop import ErrorAwareAgentLoop
from mcp_structured_errors.tool import CUSTOMER_LOOKUP_TOOL, customer_lookup


def test_customer_lookup_schema_exposes_customer_id_and_failure_mode() -> None:
    schema = CUSTOMER_LOOKUP_TOOL.input_schema

    assert CUSTOMER_LOOKUP_TOOL.name == "customer_lookup"
    assert schema["required"] == ["customer_id", "failure_mode"]
    assert set(schema["properties"]) == {"customer_id", "failure_mode"}
    assert "timeout" in schema["properties"]["failure_mode"]["enum"]


@pytest.mark.parametrize(
    ("failure_mode", "category", "retryable"),
    [
        ("timeout", "transient", True),
        ("invalid_id", "validation", False),
        ("refund_limit", "business", False),
        ("access_denied", "permission", False),
    ],
)
def test_each_failure_mode_returns_structured_error_metadata(
    failure_mode, category, retryable
) -> None:
    response = customer_lookup(customer_id="cus_1001", failure_mode=failure_mode)

    assert response["isError"] is True
    assert set(response["error"]) == {
        "errorCategory",
        "isRetryable",
        "description",
    }
    assert response["error"]["errorCategory"] == category
    assert response["error"]["isRetryable"] is retryable
    assert isinstance(response["error"]["description"], str)
    assert response["error"]["description"].endswith(".")


def test_empty_result_is_success_not_error() -> None:
    response = customer_lookup(customer_id="cus_empty", failure_mode="empty")

    assert response == {
        "isError": False,
        "resultCount": 0,
        "customers": [],
    }


def test_access_failure_is_retryable_transient_not_empty_success() -> None:
    response = customer_lookup(customer_id="cus_1001", failure_mode="access_failure")

    assert response["isError"] is True
    assert response["error"]["errorCategory"] == "transient"
    assert response["error"]["isRetryable"] is True
    assert "resultCount" not in response


def test_agent_retries_transient_errors_with_backoff_then_succeeds() -> None:
    delays: list[float] = []
    result = ErrorAwareAgentLoop(sleeper=delays.append).run(
        customer_id="cus_1001",
        failure_mode="timeout",
    )

    assert result.final_action == "return_success"
    assert [attempt.action for attempt in result.attempts] == [
        "retry_transient",
        "retry_transient",
        "return_success",
    ]
    assert delays == [0.1, 0.2]
    assert result.backoff_delays == (0.1, 0.2)


def test_agent_gives_up_after_retryable_access_failure_exhausts_retries() -> None:
    delays: list[float] = []
    result = ErrorAwareAgentLoop(sleeper=delays.append).run(
        customer_id="cus_1001",
        failure_mode="access_failure",
    )

    assert result.final_action == "give_up"
    assert len(result.attempts) == 4
    assert delays == [0.1, 0.2, 0.4]


def test_agent_fixes_validation_input_instead_of_blind_retry() -> None:
    result = ErrorAwareAgentLoop().run(
        customer_id="1001",
        failure_mode="invalid_id",
    )

    assert result.final_action == "return_success"
    assert [attempt.action for attempt in result.attempts] == [
        "fix_input",
        "return_success",
    ]
    assert result.fixed_customer_id == "cus_1001"
    assert result.backoff_delays == ()


def test_agent_escalates_business_error_without_retrying() -> None:
    result = ErrorAwareAgentLoop().run(
        customer_id="cus_1001",
        failure_mode="refund_limit",
    )

    assert result.final_action == "escalate_human"
    assert len(result.attempts) == 1
    assert result.backoff_delays == ()


def test_agent_requests_credentials_for_permission_error_without_retrying() -> None:
    result = ErrorAwareAgentLoop().run(
        customer_id="cus_1001",
        failure_mode="access_denied",
    )

    assert result.final_action == "request_credentials"
    assert len(result.attempts) == 1
    assert result.backoff_delays == ()


def test_agent_does_not_retry_empty_success() -> None:
    result = ErrorAwareAgentLoop().run(
        customer_id="cus_empty",
        failure_mode="empty",
    )

    assert result.final_action == "return_empty"
    assert len(result.attempts) == 1
    assert result.backoff_delays == ()
