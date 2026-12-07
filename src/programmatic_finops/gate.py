from __future__ import annotations

from programmatic_finops.models import SessionState, ToolResult, VerificationStatus

BLOCKED_REFUND_MESSAGE = "Refund blocked: customer verification required via get_customer."


class PrerequisiteGate:
    """Programmatic guardrail for financial operations."""

    def __init__(self, session_state: SessionState | None = None) -> None:
        self.session_state = session_state or SessionState()

    def record_verified_customer(self, customer_id: str) -> None:
        self.session_state.verified_customer_id = customer_id
        self.session_state.verification_status = VerificationStatus.VERIFIED

    def record_unverified_customer(self) -> None:
        self.session_state.verified_customer_id = None
        self.session_state.verification_status = VerificationStatus.UNVERIFIED

    def assert_can_refund(self, customer_id: str) -> ToolResult:
        if not self.session_state.has_verified_customer:
            return ToolResult(
                tool_name="process_refund",
                success=False,
                error=BLOCKED_REFUND_MESSAGE,
            )
        if customer_id != self.session_state.verified_customer_id:
            return ToolResult(
                tool_name="process_refund",
                success=False,
                error=(
                    "Refund blocked: requested customer does not match the "
                    "verified customer in this session."
                ),
            )
        return ToolResult(
            tool_name="process_refund",
            success=True,
            data={"customer_id": customer_id},
        )
