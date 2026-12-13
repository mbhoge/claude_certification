from __future__ import annotations

from collections.abc import Callable
from typing import Any

from mcp_structured_errors.models import AgentLoopResult, AttemptRecord, FailureMode
from mcp_structured_errors.tool import customer_lookup


class ErrorAwareAgentLoop:
    def __init__(
        self,
        *,
        max_retries: int = 3,
        sleeper: Callable[[float], None] | None = None,
    ) -> None:
        self.max_retries = max_retries
        self.sleeper = sleeper or (lambda _delay: None)

    def run(
        self,
        *,
        customer_id: str,
        failure_mode: FailureMode = "none",
    ) -> AgentLoopResult:
        attempts: list[AttemptRecord] = []
        backoff_delays: list[float] = []
        current_customer_id = customer_id
        current_failure_mode = failure_mode
        retries_used = 0
        validation_fixed = False
        attempt_number = 1

        while True:
            response = customer_lookup(
                customer_id=current_customer_id,
                failure_mode=_mode_for_attempt(current_failure_mode, attempt_number),
            )

            if not response["isError"]:
                action = "return_empty" if response["resultCount"] == 0 else "return_success"
                attempts.append(
                    AttemptRecord(
                        attempt=attempt_number,
                        customer_id=current_customer_id,
                        failure_mode=_mode_for_attempt(current_failure_mode, attempt_number),
                        response=response,
                        action=action,
                    )
                )
                return AgentLoopResult(
                    final_action=action,
                    attempts=tuple(attempts),
                    backoff_delays=tuple(backoff_delays),
                    final_response=response,
                    fixed_customer_id=current_customer_id
                    if current_customer_id != customer_id
                    else None,
                )

            error = response["error"]
            category = error["errorCategory"]
            retryable = error["isRetryable"]

            if category == "transient" and retryable:
                if retries_used >= self.max_retries:
                    attempts.append(
                        _attempt(
                            attempt_number,
                            current_customer_id,
                            _mode_for_attempt(current_failure_mode, attempt_number),
                            response,
                            "give_up",
                        )
                    )
                    return AgentLoopResult(
                        final_action="give_up",
                        attempts=tuple(attempts),
                        backoff_delays=tuple(backoff_delays),
                        final_response=response,
                    )

                attempts.append(
                    _attempt(
                        attempt_number,
                        current_customer_id,
                        _mode_for_attempt(current_failure_mode, attempt_number),
                        response,
                        "retry_transient",
                    )
                )
                delay = round(0.1 * (2**retries_used), 3)
                backoff_delays.append(delay)
                self.sleeper(delay)
                retries_used += 1
                attempt_number += 1
                continue

            if category == "validation" and not validation_fixed:
                attempts.append(
                    _attempt(
                        attempt_number,
                        current_customer_id,
                        current_failure_mode,
                        response,
                        "fix_input",
                    )
                )
                current_customer_id = _normalize_customer_id(current_customer_id)
                current_failure_mode = "none"
                validation_fixed = True
                attempt_number += 1
                continue

            if category == "business":
                action = "escalate_human"
            elif category == "permission":
                action = "request_credentials"
            else:
                action = "give_up"

            attempts.append(
                _attempt(
                    attempt_number,
                    current_customer_id,
                    current_failure_mode,
                    response,
                    action,
                )
            )
            return AgentLoopResult(
                final_action=action,
                attempts=tuple(attempts),
                backoff_delays=tuple(backoff_delays),
                final_response=response,
            )


def _mode_for_attempt(failure_mode: FailureMode, attempt_number: int) -> FailureMode:
    if failure_mode == "timeout" and attempt_number >= 3:
        return "none"
    return failure_mode


def _normalize_customer_id(customer_id: str) -> str:
    stripped = customer_id.strip()
    if stripped.startswith("cus_"):
        return stripped
    digits = "".join(character for character in stripped if character.isdigit())
    return f"cus_{digits.zfill(4)}"


def _attempt(
    attempt_number: int,
    customer_id: str,
    failure_mode: FailureMode,
    response: dict[str, Any],
    action,
) -> AttemptRecord:
    return AttemptRecord(
        attempt=attempt_number,
        customer_id=customer_id,
        failure_mode=failure_mode,
        response=response,
        action=action,
    )
