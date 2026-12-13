from __future__ import annotations

from pathlib import Path

from session_management_strategies.analyzer import reanalyze_files
from session_management_strategies.models import AdviceItem, AdviceReport, StructuredSummary


def fresh_session_with_summary(
    summary: StructuredSummary, directory: str | Path, changed_files: tuple[str, ...]
) -> AdviceReport:
    prompt_context = summary.as_prompt_context()
    remaining_findings = {
        finding.file_name: finding
        for finding in reanalyze_files(directory, changed_files)
    }

    advice: list[AdviceItem] = []
    for file_name in changed_files:
        remaining = remaining_findings.get(file_name)
        if remaining:
            advice.append(
                AdviceItem(
                    file_name=file_name,
                    message=f"Fresh targeted re-analysis still finds: {remaining.issue}",
                    stale=False,
                    evidence=f"Summary injected with {len(prompt_context)} characters; current file still matches {remaining.pattern_id}.",
                )
            )
        else:
            advice.append(
                AdviceItem(
                    file_name=file_name,
                    message="Fresh targeted re-analysis finds the prior issue resolved.",
                    stale=False,
                    evidence="Current file was re-read after fixes; no old transcript tool result was reused.",
                )
            )

    return AdviceReport(
        session_name="fresh-summary-injection",
        reanalyzed_files=changed_files,
        advice=tuple(advice),
    )
