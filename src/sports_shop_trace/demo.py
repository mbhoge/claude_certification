from __future__ import annotations

from sports_shop_trace.fixture import validate_fixture
from sports_shop_trace.workflow import run_workflow


def main() -> None:
    print("# Sports Shop Trace Demo")
    print()

    validation = validate_fixture()
    print("## Fixture Validation")
    print(f"root: {validation.root}")
    print(f"ok: {validation.ok}")
    print(f"expected files: {len(validation.expected_files)}")
    if validation.errors:
        for error in validation.errors:
            print(f"- error: {error}")

    result = run_workflow()
    print()
    print("## Offline Workflow")
    for step in result.steps:
        print(f"### {step.step}")
        for call in step.tool_calls:
            detail = ""
            if call.tool_name == "Grep":
                detail = f" pattern={call.tool_input.get('pattern')!r}"
            elif call.tool_name == "Glob":
                detail = f" pattern={call.tool_input.get('pattern')!r}"
            elif call.tool_name == "Edit":
                old = call.tool_input.get("old_string", "")
                detail = f" ok={call.ok} old_len={len(old)}"
            elif call.tool_name == "Read":
                detail = f" file={call.tool_input.get('file_path')}"
            print(f"- {call.tool_name}{detail}")
        for note in step.notes:
            print(f"  note: {note}")

    print()
    print("## Tool Log")
    print(f"path: {result.tool_log_path}")
    for line in result.tool_log_lines:
        print(f"- {line}")

    print()
    print(f"Exam Edit uniqueness fallback: {result.exam_edit_fallback}")


if __name__ == "__main__":
    main()
