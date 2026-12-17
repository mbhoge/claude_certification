from __future__ import annotations

from pathlib import Path

from sports_shop_trace.fixture import sports_shop_root
from sports_shop_trace.models import WorkflowResult, WorkflowStepResult
from sports_shop_trace.tools_sim import ToolSimulator, copy_sports_shop


def run_workflow(
    *,
    work_root: Path | None = None,
    tool_log: Path | None = None,
) -> WorkflowResult:
    source = sports_shop_root()
    if work_root is None:
        work_root = source.parent / ".sports-shop-work"
    copy_sports_shop(source, work_root)

    log_path = tool_log or (work_root.parent / "tool-log-offline.txt")
    sim = ToolSimulator(work_root, log_path)
    steps: list[WorkflowStepResult] = []

    # Step 1: Find every file that calls processLegacyOrder — Grep, not Glob.
    callers = sim.grep("processLegacyOrder")
    caller_paths = sorted({match["path"] for match in callers.result})
    steps.append(
        WorkflowStepResult(
            step="find_callers",
            tool_calls=(callers,),
            notes=(
                f"Grep hits: {', '.join(caller_paths)}",
                "Checkout.ts is absent because it uses the barrel alias.",
            ),
        )
    )

    # Step 2: Find test files for those callers — Glob, not Grep.
    glob_op = sim.glob("**/OrderProcessor.test.*")
    glob_rh = sim.glob("**/RefundHandler.test.*")
    steps.append(
        WorkflowStepResult(
            step="find_tests",
            tool_calls=(glob_op, glob_rh),
            notes=(
                "Test files do not contain processLegacyOrder, so Grep would miss them.",
            ),
        )
    )

    # Step 3: Alias discovery — Read barrel then Grep submitLegacyOrder.
    barrel = sim.read("utils/index.ts")
    alias = sim.grep("submitLegacyOrder")
    alias_paths = sorted({match["path"] for match in alias.result})
    steps.append(
        WorkflowStepResult(
            step="find_alias",
            tool_calls=(barrel, alias),
            notes=(
                f"Alias Grep hits: {', '.join(alias_paths)}",
                "Only previously discovered files are read; not the whole tree.",
            ),
        )
    )

    # Step 4: Refactor OrderProcessor with Edit (not Write).
    edit_import = sim.edit(
        "src/OrderProcessor.ts",
        'import { processLegacyOrder } from "./legacyOrders";',
        'import { processOrder } from "./legacyOrders";',
    )
    edit_call = sim.edit(
        "src/OrderProcessor.ts",
        "return processLegacyOrder(orderId);",
        "return processOrder(orderId, { validate: true });",
    )
    steps.append(
        WorkflowStepResult(
            step="edit_order_processor",
            tool_calls=(edit_import, edit_call),
            notes=("Edit sends only old/new strings; no Write for this file.",),
        )
    )

    # Step 5: RefundHandler — short Edit fails uniqueness; long Edit targets handleRefund.
    short_edit = sim.edit(
        "src/RefundHandler.ts",
        "return processLegacyOrder(orderId);",
        "return processOrder(orderId, { validate: true });",
    )
    import_edit = sim.edit(
        "src/RefundHandler.ts",
        'import { processLegacyOrder } from "./legacyOrders";',
        'import { processLegacyOrder, processOrder } from "./legacyOrders";',
    )
    long_old = (
        "export async function handleRefund(orderId: string) {\n"
        "  return processLegacyOrder(orderId);\n"
        "}"
    )
    long_new = (
        "export async function handleRefund(orderId: string) {\n"
        "  return processOrder(orderId, { validate: true });\n"
        "}"
    )
    long_edit = sim.edit(
        "src/RefundHandler.ts",
        long_old,
        long_new,
    )
    steps.append(
        WorkflowStepResult(
            step="edit_handle_refund_only",
            tool_calls=(short_edit, import_edit, long_edit),
            notes=(
                "Short old_string matches three times and fails.",
                "Longer context Edit updates handleRefund only.",
                "Exam fallback when Edit uniqueness fails: Read + Write.",
            ),
        )
    )

    return WorkflowResult(
        steps=tuple(steps),
        tool_log_path=str(log_path),
        tool_log_lines=sim.log_lines(),
        exam_edit_fallback="Read + Write",
    )
