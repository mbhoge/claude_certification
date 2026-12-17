from __future__ import annotations

import json
from pathlib import Path

from sports_shop_trace.fixture import (
    EXPECTED_FILES,
    list_fixture_files,
    sports_shop_root,
    validate_fixture,
)
from sports_shop_trace.tools_sim import ToolSimulator, copy_sports_shop
from sports_shop_trace.workflow import run_workflow


def test_fixture_has_exactly_eleven_expected_files() -> None:
    validation = validate_fixture()
    assert validation.ok, validation.errors
    assert len(EXPECTED_FILES) == 11
    assert set(list_fixture_files()) == set(EXPECTED_FILES)

    settings = json.loads(
        (sports_shop_root() / ".claude" / "settings.json").read_text(encoding="utf-8")
    )
    assert "Bash" in settings["permissions"]["deny"]
    assert settings["hooks"]["PreToolUse"]
    assert (sports_shop_root() / ".claude" / "hooks" / "log-tool.mjs").exists()


def test_grep_finds_callers_but_not_checkout(tmp_path: Path) -> None:
    work = copy_sports_shop(sports_shop_root(), tmp_path / "sports-shop")
    sim = ToolSimulator(work, tmp_path / "tool-log.txt")
    result = sim.grep("processLegacyOrder")
    paths = {match["path"] for match in result.result}

    assert "src/OrderProcessor.ts" in paths
    assert "src/RefundHandler.ts" in paths
    assert "src/legacyOrders.ts" in paths
    assert "utils/index.ts" in paths
    assert "src/Checkout.ts" not in paths
    assert result.tool_name == "Grep"
    assert "processLegacyOrder" in result.tool_input["pattern"]


def test_glob_finds_tests_that_grep_misses(tmp_path: Path) -> None:
    work = copy_sports_shop(sports_shop_root(), tmp_path / "sports-shop")
    sim = ToolSimulator(work, tmp_path / "tool-log.txt")

    op_tests = sim.glob("**/OrderProcessor.test.*")
    rh_tests = sim.glob("**/RefundHandler.test.*")
    deprecated_in_tests = sim.grep("processLegacyOrder")
    test_hits = {
        match["path"]
        for match in deprecated_in_tests.result
        if match["path"].endswith(".test.tsx")
    }

    assert "src/OrderProcessor.test.tsx" in op_tests.result
    assert "src/RefundHandler.test.tsx" in rh_tests.result
    assert test_hits == set()


def test_alias_grep_finds_checkout_via_submit_legacy_order(tmp_path: Path) -> None:
    work = copy_sports_shop(sports_shop_root(), tmp_path / "sports-shop")
    sim = ToolSimulator(work, tmp_path / "tool-log.txt")
    barrel = sim.read("utils/index.ts")
    alias = sim.grep("submitLegacyOrder")
    paths = {match["path"] for match in alias.result}

    assert "submitLegacyOrder" in barrel.result
    assert "src/Checkout.ts" in paths
    assert all(call.tool_name in {"Read", "Grep"} for call in sim.calls)


def test_order_processor_uses_edit_not_write(tmp_path: Path) -> None:
    work = copy_sports_shop(sports_shop_root(), tmp_path / "sports-shop")
    result = run_workflow(work_root=work, tool_log=tmp_path / "tool-log.txt")
    op_step = next(step for step in result.steps if step.step == "edit_order_processor")

    assert all(call.tool_name == "Edit" for call in op_step.tool_calls)
    assert all(call.ok for call in op_step.tool_calls)
    assert not any(call.tool_name == "Write" for call in op_step.tool_calls)

    updated = (work / "src" / "OrderProcessor.ts").read_text(encoding="utf-8")
    assert "processOrder(orderId, { validate: true })" in updated
    assert "processLegacyOrder" not in updated


def test_refund_handler_short_edit_fails_long_edit_updates_handle_refund_only(
    tmp_path: Path,
) -> None:
    work = copy_sports_shop(sports_shop_root(), tmp_path / "sports-shop")
    result = run_workflow(work_root=work, tool_log=tmp_path / "tool-log.txt")
    refund_step = next(
        step for step in result.steps if step.step == "edit_handle_refund_only"
    )
    short_edit, _import_edit, long_edit = refund_step.tool_calls

    assert short_edit.ok is False
    assert short_edit.result.match_count == 3
    assert long_edit.ok is True
    assert result.exam_edit_fallback == "Read + Write"

    text = (work / "src" / "RefundHandler.ts").read_text(encoding="utf-8")
    assert "handleRefund" in text
    assert "processOrder(orderId, { validate: true })" in text
    assert text.count("processLegacyOrder(orderId)") == 2
    assert "handleExchange" in text and "handleCancellation" in text


def test_workflow_tool_log_order(tmp_path: Path) -> None:
    work = copy_sports_shop(sports_shop_root(), tmp_path / "sports-shop")
    result = run_workflow(work_root=work, tool_log=tmp_path / "tool-log.txt")
    names = [line.split(" ", 1)[0] for line in result.tool_log_lines]

    assert names[0] == "Grep"
    assert "Glob" in names
    assert "Read" in names
    assert names.count("Edit") >= 3
    assert "processLegacyOrder" in result.tool_log_lines[0]
    assert result.tool_names[0] == "Grep"
