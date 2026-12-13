from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

ErrorCategory = Literal["transient", "validation", "business", "permission"]
FailureMode = Literal[
    "none",
    "timeout",
    "invalid_id",
    "refund_limit",
    "access_denied",
    "empty",
    "access_failure",
]
RecoveryAction = Literal[
    "return_success",
    "return_empty",
    "retry_transient",
    "fix_input",
    "escalate_human",
    "request_credentials",
    "give_up",
]


@dataclass(frozen=True)
class ToolDefinition:
    name: str
    description: str
    input_schema: dict[str, Any]


@dataclass(frozen=True)
class CustomerRecord:
    customer_id: str
    name: str
    email: str
    refund_limit: float


@dataclass(frozen=True)
class AttemptRecord:
    attempt: int
    customer_id: str
    failure_mode: FailureMode
    response: dict[str, Any]
    action: RecoveryAction


@dataclass(frozen=True)
class AgentLoopResult:
    final_action: RecoveryAction
    attempts: tuple[AttemptRecord, ...]
    backoff_delays: tuple[float, ...] = field(default_factory=tuple)
    final_response: dict[str, Any] | None = None
    fixed_customer_id: str | None = None
