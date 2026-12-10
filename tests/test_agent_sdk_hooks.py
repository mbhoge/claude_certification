from __future__ import annotations

from agent_sdk_hooks.agent import HooksAgent
from agent_sdk_hooks.tools import AML_CHECK, TOOL_A, TOOL_B, TOOL_C, TRANSFER_FUNDS


def test_mixed_format_tools_expose_expected_schemas_and_raw_formats() -> None:
    agent = HooksAgent()
    tool_a = agent.run_tool("tool_a", record_id="a")
    tool_b = agent.run_tool("tool_b", record_id="b")
    tool_c = agent.run_tool("tool_c", record_id="c")

    assert TOOL_A.input_schema["required"] == ["record_id"]
    assert TOOL_B.input_schema["required"] == ["record_id"]
    assert TOOL_C.input_schema["required"] == ["record_id"]
    assert isinstance(tool_a.raw_output["date"], int)
    assert tool_a.raw_output["status"] == 1
    assert tool_b.raw_output["date"] == "2025-01-01"
    assert tool_b.raw_output["status"] == "processed"
    assert tool_c.raw_output["date"] == "01/01/2025"
    assert tool_c.raw_output["status"] == "P"


def test_post_tool_use_normalizes_dates_and_statuses() -> None:
    results = HooksAgent().run_mixed_format_tools()

    assert [result.model_output["date"] for result in results] == [
        "2025-01-01",
        "2025-01-01",
        "2025-01-01",
    ]
    assert [result.model_output["status"] for result in results] == [
        "processed",
        "processed",
        "pending",
    ]


def test_model_facing_outputs_are_consistent_across_mixed_format_tools() -> None:
    agent = HooksAgent()
    agent.run_mixed_format_tools()

    for output in agent.session_state.model_outputs:
        if output["record_id"].startswith("rec_"):
            assert output["date"] == "2025-01-01"
            assert output["status"] in {"pending", "processed", "failed"}


def test_refunds_above_500_are_denied_before_execution() -> None:
    agent = HooksAgent()

    result = agent.run_tool("process_refund", customer_id="cus_1001", amount=750)

    assert not result.executed
    assert result.pre_hook.permission_decision == "deny"
    assert "above 500" in result.pre_hook.permission_decision_reason
    assert agent.session_state.execution_counts.get("process_refund", 0) == 0


def test_aml_gates_transfer_until_pass_result_records_session_state() -> None:
    agent = HooksAgent()

    denied = agent.run_tool(
        "transfer_funds",
        from_account="acct_a",
        to_account="acct_b",
        amount=125,
    )
    aml = agent.run_tool("aml_check", customer_id="cus_1001", risk_score=12)
    allowed = agent.run_tool(
        "transfer_funds",
        from_account="acct_a",
        to_account="acct_b",
        amount=125,
    )

    assert AML_CHECK.input_schema["required"] == ["customer_id", "risk_score"]
    assert TRANSFER_FUNDS.input_schema["required"] == [
        "from_account",
        "to_account",
        "amount",
    ]
    assert not denied.executed
    assert "aml_check" in denied.pre_hook.permission_decision_reason
    assert agent.session_state.execution_counts.get("transfer_funds", 0) == 1
    assert aml.executed
    assert agent.session_state.aml_passed
    assert allowed.executed
    assert allowed.model_output["status"] == "processed"


def test_aml_fail_does_not_unlock_transfer() -> None:
    agent = HooksAgent()

    aml = agent.run_tool("aml_check", customer_id="cus_1001", risk_score=88)
    denied = agent.run_tool(
        "transfer_funds",
        from_account="acct_a",
        to_account="acct_b",
        amount=125,
    )

    assert aml.executed
    assert aml.model_output["status"] == "fail"
    assert not agent.session_state.aml_passed
    assert not denied.executed
