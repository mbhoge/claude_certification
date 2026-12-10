from __future__ import annotations

from multi_pass_code_review.models import FileReview, Finding, SinglePassReview, SourceFile
from multi_pass_code_review.per_file import _local_findings


class SinglePassReviewer:
    def review(self, files: list[SourceFile]) -> SinglePassReview:
        reviews: list[FileReview] = []
        flagged_patterns: dict[str, set[str]] = {}
        ignored_patterns: dict[str, set[str]] = {}

        for file in files:
            local_findings = _local_findings(file)
            visible_findings = _findings_visible_at_batch_position(file, local_findings)
            depth = _depth_for_position(file.index)

            for finding in visible_findings:
                flagged_patterns.setdefault(finding.pattern_id, set()).add(file.name)
            for finding in local_findings:
                if finding not in visible_findings:
                    ignored_patterns.setdefault(finding.pattern_id, set()).add(file.name)

            reviews.append(
                FileReview(
                    file_path=file.name,
                    bug_count=len(visible_findings),
                    findings=visible_findings,
                    analysis_depth=depth,
                    notes=_notes_for_position(file.index),
                )
            )

        contradictions = _contradictory_patterns(flagged_patterns, ignored_patterns)
        return SinglePassReview(
            file_reviews=reviews,
            total_issues=sum(review.bug_count for review in reviews),
            contradictory_patterns=contradictions,
        )


def _findings_visible_at_batch_position(
    file: SourceFile, findings: list[Finding]
) -> list[Finding]:
    if file.index <= 4:
        return findings
    if file.index <= 8:
        return findings[:1]
    return []


def _depth_for_position(index: int) -> int:
    if index <= 4:
        return 5
    if index <= 8:
        return 3
    return 1


def _notes_for_position(index: int) -> str:
    if index <= 4:
        return "Detailed single-pass analysis with specific line references."
    if index <= 8:
        return "Compressed single-pass analysis; only the first obvious issue is noted."
    return "Superficial late-batch scan; no specific findings recorded."


def _contradictory_patterns(
    flagged_patterns: dict[str, set[str]], ignored_patterns: dict[str, set[str]]
) -> list[str]:
    contradictions: list[str] = []
    for pattern_id in sorted(flagged_patterns):
        flagged = sorted(flagged_patterns[pattern_id])
        ignored = sorted(ignored_patterns.get(pattern_id, set()))
        if flagged and ignored:
            contradictions.append(
                f"{pattern_id}: flagged in {', '.join(flagged)} but approved or ignored in {', '.join(ignored)}"
            )
    return contradictions
