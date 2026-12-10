from __future__ import annotations

from agent_sdk_hooks.agent import HooksAgent


def main() -> None:
    agent = HooksAgent()

    print("# PostToolUse Normalization")
    for result in agent.run_mixed_format_tools():
        print(f"{result.tool_name}: raw={result.raw_output} model={result.model_output}")

    print("\n# PreToolUse Refund Policy")
    refund = agent.run_tool("process_refund", customer_id="cus_1001", amount=750)
    print(f"Refund executed: {refund.executed}")
    print(f"Reason: {refund.pre_hook.permission_decision_reason}")

    print("\n# PreToolUse AML Policy")
    transfer_before_aml = agent.run_tool(
        "transfer_funds",
        from_account="acct_a",
        to_account="acct_b",
        amount=125,
    )
    print(f"Transfer before AML executed: {transfer_before_aml.executed}")
    print(f"Reason: {transfer_before_aml.pre_hook.permission_decision_reason}")

    aml = agent.run_tool("aml_check", customer_id="cus_1001", risk_score=12)
    print(f"AML model output: {aml.model_output}")

    transfer_after_aml = agent.run_tool(
        "transfer_funds",
        from_account="acct_a",
        to_account="acct_b",
        amount=125,
    )
    print(f"Transfer after AML executed: {transfer_after_aml.executed}")
    print(f"Transfer output: {transfer_after_aml.model_output}")


if __name__ == "__main__":
    main()
