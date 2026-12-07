from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class VerificationStatus(str, Enum):
    VERIFIED = "verified"
    UNVERIFIED = "unverified"


class ConcernType(str, Enum):
    RETURN = "return"
    BILLING_DISPUTE = "billing_dispute"
    ACCOUNT_UPDATE = "account_update"


@dataclass(frozen=True)
class CustomerRecord:
    customer_id: str
    name: str
    email: str
    verification_status: VerificationStatus


@dataclass(frozen=True)
class OrderDetails:
    order_id: str
    customer_id: str
    item: str
    amount: float
    status: str


@dataclass(frozen=True)
class ToolResult:
    tool_name: str
    success: bool
    data: dict[str, object] = field(default_factory=dict)
    error: str | None = None


@dataclass
class SessionState:
    verified_customer_id: str | None = None
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED
    order_ids_seen: list[str] = field(default_factory=list)

    @property
    def has_verified_customer(self) -> bool:
        return (
            self.verification_status == VerificationStatus.VERIFIED
            and self.verified_customer_id is not None
        )


@dataclass(frozen=True)
class RefundResult:
    customer_id: str
    amount: float
    status: str
    transaction_id: str | None = None
    error: str | None = None


@dataclass(frozen=True)
class ConcernResolution:
    concern: ConcernType
    details: str

    def __post_init__(self) -> None:
        if not self.details.strip():
            raise ValueError("ConcernResolution.details is required.")


@dataclass(frozen=True)
class HandoffSummary:
    customer_id: str
    conversation_summary: str
    root_cause_analysis: str
    refund_amount: float
    recommended_action: str
    concerns: tuple[ConcernResolution, ...]

    def __post_init__(self) -> None:
        _require_text("customer_id", self.customer_id)
        _require_text("conversation_summary", self.conversation_summary)
        _require_text("root_cause_analysis", self.root_cause_analysis)
        _require_text("recommended_action", self.recommended_action)
        if self.refund_amount < 0:
            raise ValueError("refund_amount cannot be negative.")
        if not self.concerns:
            raise ValueError("At least one concern must be included.")


def _require_text(field_name: str, value: str) -> None:
    placeholder_values = {"placeholder", "todo", "n/a", "none", "tbd"}
    normalized = value.strip().casefold()
    if not normalized:
        raise ValueError(f"{field_name} cannot be empty.")
    if normalized in placeholder_values:
        raise ValueError(f"{field_name} cannot be placeholder text.")
