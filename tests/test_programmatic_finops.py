from __future__ import annotations

import pytest

from programmatic_finops.agent import SupportAgent
from programmatic_finops.gate import BLOCKED_REFUND_MESSAGE, PrerequisiteGate
from programmatic_finops.handoff import build_handoff, validate_multi_concern_handoff
from programmatic_finops.models import (
    ConcernResolution,
    ConcernType,
    HandoffSummary,
)
from programmatic_finops.tools import (
    GET_CUSTOMER_TOOL,
    LOOKUP_ORDER_TOOL,
    PROCESS_REFUND_TOOL,
    get_customer,
    process_refund,
)


def test_tool_schemas_expose_expected_inputs() -> None:
    get_props = GET_CUSTOMER_TOOL.input_schema["properties"]
    lookup_props = LOOKUP_ORDER_TOOL.input_schema["properties"]
    refund_props = PROCESS_REFUND_TOOL.input_schema["properties"]

    assert {"name", "email"} == set(get_props)
    assert LOOKUP_ORDER_TOOL.input_schema["required"] == ["order_id"]
    assert PROCESS_REFUND_TOOL.input_schema["required"] == ["customer_id", "amount"]
    assert {"customer_id", "amount"} == set(refund_props)


def test_process_refund_is_blocked_without_verified_customer() -> None:
    gate = PrerequisiteGate()

    result = process_refund(gate=gate, customer_id="cus_1001", amount=49.99)

    assert result.status == "blocked"
    assert result.error == BLOCKED_REFUND_MESSAGE


def test_process_refund_succeeds_after_customer_verification() -> None:
    gate = PrerequisiteGate()

    verification = get_customer(gate=gate, email="ava@example.com")
    result = process_refund(gate=gate, customer_id="cus_1001", amount=49.99)

    assert verification.success
    assert verification.data["verification_status"] == "verified"
    assert result.status == "processed"
    assert result.transaction_id == "refund_cus_1001_4999"


def test_handoff_rejects_empty_or_placeholder_fields() -> None:
    with pytest.raises(ValueError, match="conversation_summary cannot be placeholder"):
        HandoffSummary(
            customer_id="cus_1001",
            conversation_summary="placeholder",
            root_cause_analysis="Billing dispute requires human approval.",
            refund_amount=49.99,
            recommended_action="Review and approve refund.",
            concerns=(
                ConcernResolution(
                    concern=ConcernType.BILLING_DISPUTE,
                    details="Customer disputes duplicate charge.",
                ),
            ),
        )


def test_multi_concern_handoff_is_complete_and_self_contained() -> None:
    scenario = SupportAgent().run_multi_concern_handoff_scenario()
    handoff = scenario.handoff
    covered = {concern.concern for concern in handoff.concerns}

    assert scenario.handoff_validation_errors == ()
    assert covered == {
        ConcernType.RETURN,
        ConcernType.BILLING_DISPUTE,
        ConcernType.ACCOUNT_UPDATE,
    }
    assert handoff.customer_id == "cus_1001"
    assert "return" in handoff.conversation_summary.casefold()
    assert "billing" in handoff.conversation_summary.casefold()
    assert "account update" in handoff.conversation_summary.casefold()
    assert "ord_9002" in handoff.root_cause_analysis
    assert handoff.refund_amount == 49.99
    assert "human agent" in handoff.recommended_action.casefold()


def test_multi_concern_validator_reports_missing_items() -> None:
    handoff = build_handoff(
        customer_id="cus_1001",
        conversation_summary="Customer asked about a return only.",
        root_cause_analysis="Return can proceed after inspection.",
        refund_amount=0,
        recommended_action="Follow return workflow.",
        concerns=(
            ConcernResolution(
                concern=ConcernType.RETURN,
                details="Customer wants to return order ord_9001.",
            ),
        ),
    )

    assert validate_multi_concern_handoff(handoff) == [
        "Missing concern: account_update",
        "Missing concern: billing_dispute",
    ]
