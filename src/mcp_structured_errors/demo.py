from __future__ import annotations

from mcp_structured_errors.agent_loop import ErrorAwareAgentLoop
from mcp_structured_errors.tool import customer_lookup


def main() -> None:
    print("# MCP Structured Errors Demo")
    print()
    print("## Direct Tool Responses")
    for mode in ["timeout", "invalid_id", "refund_limit", "access_denied"]:
        response = customer_lookup(customer_id="cus_1001", failure_mode=mode)
        error = response["error"]
        print(
            f"- {mode}: category={error['errorCategory']} "
            f"retryable={error['isRetryable']} description={error['description']}"
        )

    empty = customer_lookup(customer_id="cus_empty", failure_mode="empty")
    access_failure = customer_lookup(customer_id="cus_1001", failure_mode="access_failure")
    print()
    print("## Empty Result vs Access Failure")
    print(f"- empty: isError={empty['isError']} resultCount={empty['resultCount']}")
    print(
        "- access_failure: "
        f"isError={access_failure['isError']} "
        f"category={access_failure['error']['errorCategory']} "
        f"retryable={access_failure['error']['isRetryable']}"
    )

    print()
    print("## Agent Recovery")
    scenarios = [
        ("transient timeout", {"customer_id": "cus_1001", "failure_mode": "timeout"}),
        ("validation fix", {"customer_id": "1001", "failure_mode": "invalid_id"}),
        ("business escalation", {"customer_id": "cus_1001", "failure_mode": "refund_limit"}),
        ("permission request", {"customer_id": "cus_1001", "failure_mode": "access_denied"}),
        ("empty success", {"customer_id": "cus_empty", "failure_mode": "empty"}),
    ]
    for label, kwargs in scenarios:
        result = ErrorAwareAgentLoop().run(**kwargs)
        print(
            f"- {label}: final_action={result.final_action} "
            f"attempts={len(result.attempts)} backoff={list(result.backoff_delays)}"
        )


if __name__ == "__main__":
    main()
