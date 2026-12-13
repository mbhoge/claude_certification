from __future__ import annotations

import shutil
import tempfile
from pathlib import Path

from session_management_strategies.analyzer import analyze_codebase
from session_management_strategies.fixes import apply_three_fixes
from session_management_strategies.fresh_path import fresh_session_with_summary
from session_management_strategies.models import (
    CHANGED_FILES,
    SESSION_NAME,
    AdviceReport,
    ComparisonReport,
    PipelineResult,
)
from session_management_strategies.resume_path import resume_with_stale_context
from session_management_strategies.store import InMemorySessionStore
from session_management_strategies.summary import build_structured_summary


class SessionStrategyPipeline:
    def __init__(
        self,
        fixture_dir: str | Path | None = None,
        store: InMemorySessionStore | None = None,
    ) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        self.fixture_dir = Path(fixture_dir) if fixture_dir else repo_root / "fixtures" / "session_target"
        self.store = store or InMemorySessionStore()

    def run(self) -> PipelineResult:
        with tempfile.TemporaryDirectory() as temp_dir:
            working_dir = Path(temp_dir) / "session_target"
            shutil.copytree(self.fixture_dir, working_dir)

            session = self.store.create_named_session(SESSION_NAME)
            findings = analyze_codebase(session, working_dir)
            summary = build_structured_summary(session.name, findings)
            fixes = apply_three_fixes(working_dir)
            resumed_session = self.store.resume(SESSION_NAME)
            stale_resume = resume_with_stale_context(
                resumed_session, working_dir, fixes.changed_files
            )
            fresh_start = fresh_session_with_summary(
                summary, working_dir, fixes.changed_files
            )

        return PipelineResult(
            initial_session=session,
            summary=summary,
            fixes=fixes,
            stale_resume=stale_resume,
            fresh_start=fresh_start,
            comparison=_compare(stale_resume, fresh_start),
        )


def _compare(stale_resume: AdviceReport, fresh_start: AdviceReport) -> ComparisonReport:
    stale_count = stale_resume.contradiction_count
    fresh_is_consistent = fresh_start.contradiction_count == 0
    return ComparisonReport(
        stale_contradiction_count=stale_count,
        resume_recommends_fixed_issues=stale_count > 0,
        fresh_matches_current_state=fresh_is_consistent,
        resume_reanalyzed_files=stale_resume.reanalyzed_files,
        fresh_reanalyzed_files=fresh_start.reanalyzed_files,
        verdict="fresh start with summary injection wins after files changed",
    )
