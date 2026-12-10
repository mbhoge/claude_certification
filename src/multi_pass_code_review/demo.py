from __future__ import annotations

from pathlib import Path

from multi_pass_code_review.pipeline import CodeReviewPipeline


def main() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    target = repo_root / "fixtures" / "review_target"
    result = CodeReviewPipeline().run(target)

    print("# Multi-Pass Code Review Demo")
    print(f"Review target: {target}")
    print()
    print("| File | Single issues | Multi issues | Single depth | Multi depth |")
    print("| --- | ---: | ---: | ---: | ---: |")
    for row in result.comparison.rows:
        print(
            f"| {row.file_path} | {row.single_pass_issues} | {row.multi_pass_issues} | "
            f"{row.single_pass_depth} | {row.multi_pass_depth} |"
        )

    print()
    print(f"Single-pass total issues: {result.comparison.single_pass_total}")
    print(f"Multi-pass total issues: {result.comparison.multi_pass_total}")
    print(f"Cross-file issues found only by integration: {result.comparison.cross_file_only_count}")

    print()
    print("## Single-pass contradictory pattern evaluations")
    for artifact in result.single_pass.contradictory_patterns:
        print(f"- {artifact}")

    print()
    print("## Cross-file integration findings")
    for issue in result.multi_pass.cross_file_issues:
        files = ", ".join(issue.files)
        print(f"- {issue.issue_type} ({issue.severity}) in {files}: {issue.message}")


if __name__ == "__main__":
    main()
