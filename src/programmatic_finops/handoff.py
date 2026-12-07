from __future__ import annotations

from programmatic_finops.models import (
    ConcernResolution,
    ConcernType,
    HandoffSummary,
)

REQUIRED_MULTI_CONCERNS = {
    ConcernType.RETURN,
    ConcernType.BILLING_DISPUTE,
    ConcernType.ACCOUNT_UPDATE,
}


def build_handoff(
    *,
    customer_id: str,
    conversation_summary: str,
    root_cause_analysis: str,
    refund_amount: float,
    recommended_action: str,
    concerns: tuple[ConcernResolution, ...],
) -> HandoffSummary:
    return HandoffSummary(
        customer_id=customer_id,
        conversation_summary=conversation_summary,
        root_cause_analysis=root_cause_analysis,
        refund_amount=refund_amount,
        recommended_action=recommended_action,
        concerns=concerns,
    )


def validate_multi_concern_handoff(handoff: HandoffSummary) -> list[str]:
    covered = {concern.concern for concern in handoff.concerns}
    missing = REQUIRED_MULTI_CONCERNS - covered
    return [
        f"Missing concern: {concern.value}"
        for concern in sorted(missing, key=lambda value: value.value)
    ]
