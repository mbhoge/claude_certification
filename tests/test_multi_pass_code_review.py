from __future__ import annotations

from pathlib import Path

import pytest

from multi_pass_code_review.loader import load_source_files
from multi_pass_code_review.pipeline import CodeReviewPipeline

FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "review_target"


def test_loader_rejects_directories_with_fewer_than_ten_source_files(tmp_path) -> None:
    for index in range(9):
        (tmp_path / f"{index:02d}.ts").write_text("export const value = 1;\n")

    with pytest.raises(ValueError, match="expected at least 10 source files"):
        load_source_files(tmp_path)


def test_fixture_corpus_contains_at_least_ten_typescript_files() -> None:
    files = load_source_files(FIXTURE_DIR)

    assert len(files) == 12
    assert all(file.path.suffix == ".ts" for file in files)


def test_single_pass_depth_declines_for_later_files() -> None:
    result = CodeReviewPipeline().run(FIXTURE_DIR)
    depths = [row.single_pass_depth for row in result.comparison.rows]

    assert depths[:4] == [5, 5, 5, 5]
    assert depths[4:8] == [3, 3, 3, 3]
    assert depths[8:] == [1, 1, 1, 1]


def test_single_pass_records_contradictory_pattern_evaluation() -> None:
    result = CodeReviewPipeline().run(FIXTURE_DIR)

    assert any(
        "foreach-accumulator" in artifact and "11_reporting.ts" in artifact
        for artifact in result.single_pass.contradictory_patterns
    )


def test_per_file_reviews_keep_consistent_depth_from_first_to_last_file() -> None:
    result = CodeReviewPipeline().run(FIXTURE_DIR)
    depths = [row.multi_pass_depth for row in result.comparison.rows]

    assert depths == [5] * 12
    assert result.comparison.rows[-1].file_path == "12_utils.ts"
    assert result.comparison.rows[-1].multi_pass_issues >= 1


def test_integration_pass_finds_cross_file_issues() -> None:
    result = CodeReviewPipeline().run(FIXTURE_DIR)
    issue_types = {issue.issue_type for issue in result.multi_pass.cross_file_issues}

    assert {"api_consistency", "data_flow", "pattern_consistency"} <= issue_types


def test_comparison_report_shows_multi_pass_finds_more_issues() -> None:
    result = CodeReviewPipeline().run(FIXTURE_DIR)

    assert result.comparison.multi_pass_total > result.comparison.single_pass_total
    assert result.comparison.cross_file_only_count == 3
    assert any(
        "single-pass depth 1 vs multi-pass depth 5"
        in artifact
        for artifact in result.comparison.dilution_artifacts
    )
