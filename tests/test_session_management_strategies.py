from __future__ import annotations

import shutil
from pathlib import Path

from session_management_strategies.analyzer import analyze_codebase
from session_management_strategies.fixes import apply_three_fixes
from session_management_strategies.models import CHANGED_FILES, SESSION_NAME
from session_management_strategies.pipeline import SessionStrategyPipeline
from session_management_strategies.store import InMemorySessionStore
from session_management_strategies.summary import build_structured_summary

FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "session_target"


def test_named_session_is_created_and_can_be_resumed_by_name() -> None:
    store = InMemorySessionStore()
    result = SessionStrategyPipeline(store=store).run()
    resumed = store.resume(SESSION_NAME)

    assert store.has_session(SESSION_NAME)
    assert resumed.session_id == result.initial_session.session_id
    assert resumed.name == "ten-file-codebase-audit"


def test_initial_analysis_covers_all_ten_fixture_files() -> None:
    result = SessionStrategyPipeline().run()

    assert len(result.initial_session.tool_results) == 10
    assert len(result.initial_session.findings) == 10
    assert {finding.file_name for finding in result.initial_session.findings} == {
        f"{index:02d}_{name}.ts"
        for index, name in [
            (1, "config"),
            (2, "auth"),
            (3, "users"),
            (4, "orders"),
            (5, "payments"),
            (6, "inventory"),
            (7, "notifications"),
            (8, "shipping"),
            (9, "reports"),
            (10, "utils"),
        ]
    }


def test_structured_summary_omits_raw_tool_output() -> None:
    store = InMemorySessionStore()
    session = store.create_named_session(SESSION_NAME)
    findings = analyze_codebase(session, FIXTURE_DIR)
    summary = build_structured_summary(session.name, findings)
    prompt_context = summary.as_prompt_context()

    assert len(summary.items) == 10
    assert summary.items[0].file_name == "01_config.ts"
    assert summary.items[0].severity == "critical"
    assert summary.items[0].recommendation
    assert "export " not in prompt_context
    assert "sk_live_demo_secret" not in prompt_context


def test_fix_step_modifies_exactly_three_files(tmp_path) -> None:
    working_dir = tmp_path / "session_target"
    shutil.copytree(FIXTURE_DIR, working_dir)

    result = apply_three_fixes(working_dir)

    assert result.changed_files == CHANGED_FILES
    assert 'user.role === "admin"' in (working_dir / "02_auth.ts").read_text()
    assert "amount <= 0" in (working_dir / "05_payments.ts").read_text()
    assert "rows.length === 0" in (working_dir / "09_reports.ts").read_text()


def test_resumed_session_produces_stale_advice_about_fixed_files() -> None:
    result = SessionStrategyPipeline().run()

    assert result.stale_resume.contradiction_count == 3
    assert any(
        item.file_name == "02_auth.ts"
        and item.stale
        and 'user.role = "admin"' in item.evidence
        for item in result.stale_resume.advice
    )


def test_fresh_session_reanalyzes_only_changed_files() -> None:
    result = SessionStrategyPipeline().run()

    assert result.fresh_start.reanalyzed_files == CHANGED_FILES
    assert result.fresh_start.contradiction_count == 0
    assert all("prior issue resolved" in item.message for item in result.fresh_start.advice)


def test_comparison_marks_fresh_start_as_more_consistent_after_changes() -> None:
    result = SessionStrategyPipeline().run()

    assert result.comparison.resume_recommends_fixed_issues
    assert result.comparison.fresh_matches_current_state
    assert result.comparison.stale_contradiction_count == 3
    assert result.comparison.fresh_reanalyzed_files == CHANGED_FILES
    assert result.comparison.verdict == "fresh start with summary injection wins after files changed"
