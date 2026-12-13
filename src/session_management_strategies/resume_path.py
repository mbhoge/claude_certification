from __future__ import annotations

from pathlib import Path

from session_management_strategies.analyzer import reanalyze_files
from session_management_strategies.models import AdviceItem, AdviceReport, SessionRecord


def resume_with_stale_context(
    session: SessionRecord, directory: str | Path, changed_files: tuple[str, ...]
) -> AdviceReport:
    current_findings = {
        finding.file_name: finding
        for finding in reanalyze_files(directory, changed_files)
    }
    transcript_by_file = {result.file_name: result.content for result in session.tool_results}
    advice: list[AdviceItem] = []

    for finding in session.findings:
        if finding.file_name not in changed_files:
            continue
        current_still_has_issue = finding.file_name in current_findings
        old_content = transcript_by_file[finding.file_name]
        stale = not current_still_has_issue
        advice.append(
            AdviceItem(
                file_name=finding.file_name,
                message=(
                    f"Resume recommends: {finding.recommendation} "
                    f"because prior tool results still show {finding.issue}"
                ),
                stale=stale,
                evidence=(
                    f"Old transcript line {finding.line} still contains stale code: "
                    f"{_line_at(old_content, finding.line)}"
                ),
            )
        )

    return AdviceReport(
        session_name=session.name,
        reanalyzed_files=tuple(result.file_name for result in session.tool_results),
        advice=tuple(advice),
    )


def _line_at(content: str, line_number: int) -> str:
    lines = content.splitlines()
    if 1 <= line_number <= len(lines):
        return lines[line_number - 1].strip()
    return "<line unavailable>"
