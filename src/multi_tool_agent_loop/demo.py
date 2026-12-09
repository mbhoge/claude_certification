from __future__ import annotations

from multi_tool_agent_loop.loop import AgentLoop


def main() -> None:
    loop = AgentLoop()
    result = loop.run(
        "Search for the exercise reference value, then calculate double that value."
    )
    print("# Multi-Tool Agent Loop Demo")
    print(f"Stop reason: {result.stop_reason}")
    print(f"Iterations: {result.iterations}")
    print(f"Tool iterations: {result.tool_iterations}")
    for tool_result in result.tool_results:
        print(f"- {tool_result.name}: {tool_result.result}")
    print(f"Final answer: {result.final_text}")


if __name__ == "__main__":
    main()
