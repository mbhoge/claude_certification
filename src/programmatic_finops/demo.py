from __future__ import annotations

from programmatic_finops.agent import SupportAgent


def main() -> None:
    agent = SupportAgent()

    bypass = agent.run_bypass_then_verify_scenario()
    print("# Refund Gate Scenario")
    print(f"First attempt: {bypass.first_attempt.status} - {bypass.first_attempt.error}")
    print(f"Verification: {bypass.verification.data}")
    print(
        "Retry: "
        f"{bypass.retry.status} - transaction_id={bypass.retry.transaction_id}"
    )

    multi = agent.run_multi_concern_handoff_scenario()
    print("\n# Multi-Concern Handoff")
    print(f"Customer lookup: {multi.customer_lookup.data}")
    print(f"Return order: {multi.return_order_lookup.data}")
    print(f"Billing order: {multi.billing_order_lookup.data}")
    print(f"Customer ID: {multi.handoff.customer_id}")
    print(f"Conversation summary: {multi.handoff.conversation_summary}")
    print(f"Root cause: {multi.handoff.root_cause_analysis}")
    print(f"Refund amount: {multi.handoff.refund_amount}")
    print(f"Recommended action: {multi.handoff.recommended_action}")
    print(f"Concern count: {len(multi.handoff.concerns)}")
    print(f"Validation errors: {list(multi.handoff_validation_errors)}")


if __name__ == "__main__":
    main()
