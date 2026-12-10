from __future__ import annotations

from pathlib import Path

from multi_pass_code_review.integration import CrossFileIntegrationPass
from multi_pass_code_review.loader import load_source_files
from multi_pass_code_review.models import (
    ComparisonReport,
    ComparisonRow,
    MultiPassReview,
    PipelineResult,
)
from multi_pass_code_review.per_file import PerFileLocalReviewer
from multi_pass_code_review.single_pass import SinglePassReviewer


class CodeReviewPipeline:
    def __init__(
        self,
        single_pass_reviewer: SinglePassReviewer | None = None,
        per_file_reviewer: PerFileLocalReviewer | None = None,
        integration_pass: CrossFileIntegrationPass | None = None,
    ) -> None:
        self.single_pass_reviewer = single_pass_reviewer or SinglePassReviewer()
        self.per_file_reviewer = per_file_reviewer or PerFileLocalReviewer()
        self.integration_pass = integration_pass or CrossFileIntegrationPass()

    def run(self, directory: str | Path) -> PipelineResult:
        files = load_source_files(directory)
        single_pass = self.single_pass_reviewer.review(files)
        per_file_reviews = self.per_file_reviewer.review(files)
        cross_file_issues = self.integration_pass.review(files, per_file_reviews)
        multi_pass = MultiPassReview(
            file_reviews=per_file_reviews,
            cross_file_issues=cross_file_issues,
            total_issues=sum(review.bug_count for review in per_file_reviews)
            + len(cross_file_issues),
        )

        return PipelineResult(
            single_pass=single_pass,
            multi_pass=multi_pass,
            comparison=_compare(single_pass.file_reviews, multi_pass),
        )


def _compare(single_file_reviews, multi_pass: MultiPassReview) -> ComparisonReport:
    multi_by_path = {review.file_path: review for review in multi_pass.file_reviews}
    rows = [
        ComparisonRow(
            file_path=review.file_path,
            single_pass_issues=review.bug_count,
            multi_pass_issues=multi_by_path[review.file_path].bug_count,
            single_pass_depth=review.analysis_depth,
            multi_pass_depth=multi_by_path[review.file_path].analysis_depth,
        )
        for review in single_file_reviews
    ]

    single_total = sum(row.single_pass_issues for row in rows)
    return ComparisonReport(
        rows=rows,
        single_pass_total=single_total,
        multi_pass_total=multi_pass.total_issues,
        cross_file_only_count=len(multi_pass.cross_file_issues),
        dilution_artifacts=_dilution_artifacts(rows, multi_pass),
    )


def _dilution_artifacts(
    rows: list[ComparisonRow], multi_pass: MultiPassReview
) -> list[str]:
    artifacts: list[str] = []
    for row in rows:
        if row.single_pass_depth < row.multi_pass_depth:
            artifacts.append(
                f"{row.file_path}: single-pass depth {row.single_pass_depth} vs multi-pass depth {row.multi_pass_depth}"
            )
        if row.single_pass_issues < row.multi_pass_issues:
            artifacts.append(
                f"{row.file_path}: single-pass found {row.single_pass_issues} local issue(s), multi-pass found {row.multi_pass_issues}"
            )
    return artifacts
