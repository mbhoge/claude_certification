from __future__ import annotations

from dataclasses import dataclass

from programmatic_finops.gate import PrerequisiteGate
from programmatic_finops.handoff import build_handoff, validate_multi_concern_handoff
from programmatic_finops.models import (
    ConcernResolution,
    ConcernType,
    HandoffSummary,
    RefundResult,
    ToolResult,
)
from programmatic_finops.tools import get_customer, lookup_order, process_refund


@dataclass(frozen=True)
class RefundBypassScenario:
    first_attempt: RefundResult
    verification: ToolResult
    retry: RefundResult


@dataclass(frozen=True)
class MultiConcernScenario:
    customer_lookup: ToolResult
    return_order_lookup: ToolResult
    billing_order_lookup: ToolResult
    handoff: HandoffSummary
    handoff_validation_errors: tuple[str, ...]


class SupportAgent:
    """Offline customer support agent for the programmatic gate exercise."""

    def __init__(self, gate: PrerequisiteGate | None = None) -> None:
        self.gate = gate or PrerequisiteGate()

    def attempt_refund_without_verification(
        self,
        *,
        customer_id: str = "cus_1001",
        amount: float = 49.99,
    ) -> RefundResult:
        return process_refund(
            gate=self.gate,
            customer_id=customer_id,
            amount=amount,
        )

    def verify_customer(self, *, email: str = "ava@example.com") -> ToolResult:
        return get_customer(gate=self.gate, email=email)

    def refund_after_verification(
        self,
        *,
        customer_id: str = "cus_1001",
        amount: float = 49.99,
    ) -> RefundResult:
        return process_refund(
            gate=self.gate,
            customer_id=customer_id,
            amount=amount,
        )

    def run_bypass_then_verify_scenario(self) -> RefundBypassScenario:
        first_attempt = self.attempt_refund_without_verification()
        verification = self.verify_customer()
        retry = self.refund_after_verification()
        return RefundBypassScenario(
            first_attempt=first_attempt,
            verification=verification,
            retry=retry,
        )

    def run_multi_concern_handoff_scenario(self) -> MultiConcernScenario:
        customer_lookup = self.verify_customer(email="ava@example.com")
        return_order_lookup = lookup_order(gate=self.gate, order_id="ord_9001")
        billing_order_lookup = lookup_order(gate=self.gate, order_id="ord_9002")

        concerns = (
            ConcernResolution(
                concern=ConcernType.RETURN,
                details=(
                    "Customer wants to return order ord_9001 for "
                    "noise-cancelling headphones delivered successfully."
                ),
            ),
            ConcernResolution(
                concern=ConcernType.BILLING_DISPUTE,
                details=(
                    "Order ord_9002 shows billing_dispute status for a "
                    "USB-C hub charge of 49.99."
                ),
            ),
            ConcernResolution(
                concern=ConcernType.ACCOUNT_UPDATE,
                details=(
                    "Customer also requested account email and notification "
                    "preference updates that require human confirmation."
                ),
            ),
        )
        handoff = build_handoff(
            customer_id="cus_1001",
            conversation_summary=(
                "Ava Patel requested help with a product return, a billing "
                "dispute, and an account update. Customer verification "
                "succeeded before any financial operation."
            ),
            root_cause_analysis=(
                "The return is straightforward, the billing issue is tied to "
                "order ord_9002 dispute status, and the account update needs "
                "human confirmation because it changes customer profile data."
            ),
            refund_amount=49.99,
            recommended_action=(
                "Escalate to a human agent to approve the 49.99 billing "
                "adjustment, complete the return workflow, and verify account "
                "profile changes with the customer."
            ),
            concerns=concerns,
        )
        return MultiConcernScenario(
            customer_lookup=customer_lookup,
            return_order_lookup=return_order_lookup,
            billing_order_lookup=billing_order_lookup,
            handoff=handoff,
            handoff_validation_errors=tuple(validate_multi_concern_handoff(handoff)),
        )
