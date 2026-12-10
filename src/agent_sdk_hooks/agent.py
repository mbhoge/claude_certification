from __future__ import annotations

from agent_sdk_hooks.hooks import HookRunner
from agent_sdk_hooks.models import SessionState, ToolCall, ToolRunResult
from agent_sdk_hooks.tools import execute_tool


class HooksAgent:
    def __init__(
        self,
        *,
        session_state: SessionState | None = None,
        hook_runner: HookRunner | None = None,
    ) -> None:
        self.session_state = session_state or SessionState()
        self.hook_runner = hook_runner or HookRunner(self.session_state)

    def run_tool(self, name: str, **tool_input: object) -> ToolRunResult:
        tool_call = ToolCall(name=name, input=dict(tool_input))
        pre_hook = self.hook_runner.run_pre_tool_use(tool_call)
        if pre_hook.permission_decision == "deny":
            return ToolRunResult(
                tool_name=name,
                executed=False,
                pre_hook=pre_hook,
            )

        raw_output = execute_tool(name, tool_call.input)
        self.session_state.record_execution(name)
        post_hook = self.hook_runner.run_post_tool_use(
            tool_name=name,
            tool_output=raw_output,
        )
        return ToolRunResult(
            tool_name=name,
            executed=True,
            raw_output=raw_output,
            model_output=post_hook.updated_tool_output,
            pre_hook=pre_hook,
            post_hook=post_hook,
        )

    def run_mixed_format_tools(self) -> tuple[ToolRunResult, ToolRunResult, ToolRunResult]:
        return (
            self.run_tool("tool_a", record_id="rec_a"),
            self.run_tool("tool_b", record_id="rec_b"),
            self.run_tool("tool_c", record_id="rec_c"),
        )
