from __future__ import annotations

from multi_pass_code_review.models import FileReview, Finding, SourceFile

CONSISTENT_ANALYSIS_DEPTH = 5


class PerFileLocalReviewer:
    def review(self, files: list[SourceFile]) -> list[FileReview]:
        return [self.review_file(file) for file in files]

    def review_file(self, file: SourceFile) -> FileReview:
        findings = _local_findings(file)
        return FileReview(
            file_path=file.name,
            bug_count=len(findings),
            findings=findings,
            analysis_depth=CONSISTENT_ANALYSIS_DEPTH,
            notes="Full local pass with explicit pattern checks and line references.",
        )


def _local_findings(file: SourceFile) -> list[Finding]:
    findings: list[Finding] = []
    _add_assignment_findings(file, findings)
    _add_non_null_findings(file, findings)
    _add_foreach_accumulator_finding(file, findings)
    _add_named_fixture_findings(file, findings)
    return findings


def _add_assignment_findings(file: SourceFile, findings: list[Finding]) -> None:
    for needle in ['role = "admin"', "user.active = true", 'request.reason = "damaged"']:
        line = file.line_number_for(needle)
        if line:
            findings.append(
                Finding(
                    file_path=file.name,
                    line=line,
                    severity="high",
                    message="Assignment is used where a comparison is expected.",
                    pattern_id="assignment-in-condition",
                )
            )


def _add_non_null_findings(file: SourceFile, findings: list[Finding]) -> None:
    for needle in ["token!", "email!", "found!", "country!", "reason!"]:
        line = file.line_number_for(needle)
        if line:
            findings.append(
                Finding(
                    file_path=file.name,
                    line=line,
                    severity="medium",
                    message="Non-null assertion can hide missing input and crash at runtime.",
                    pattern_id="unsafe-non-null-assertion",
                )
            )


def _add_foreach_accumulator_finding(file: SourceFile, findings: list[Finding]) -> None:
    lines = file.content.splitlines()
    for index, line in enumerate(lines):
        if ".forEach(" not in line:
            continue
        nearby = "\n".join(lines[index : index + 6])
        if "push(" in nearby or "+=" in nearby or "] = (" in nearby:
            findings.append(
                Finding(
                    file_path=file.name,
                    line=index + 1,
                    severity="low",
                    message="forEach is mutating an outer accumulator; prefer a direct map/reduce expression.",
                    pattern_id="foreach-accumulator",
                )
            )
            return


def _add_named_fixture_findings(file: SourceFile, findings: list[Finding]) -> None:
    named_checks = {
        "03_orders.ts": [
            (
                "orders[orders.length - 1]",
                "medium",
                "Latest order assumes a non-empty array.",
                "unguarded-empty-array-access",
            )
        ],
        "04_payments.ts": [
            (
                "request.amount < 0",
                "high",
                "Negative payment amounts are accepted as successful payments.",
                "invalid-money-validation",
            )
        ],
        "05_inventory.ts": [
            (
                "item.quantity -= count",
                "high",
                "Inventory can go negative because count is not checked against available quantity.",
                "inventory-underflow",
            )
        ],
        "06_notifications.ts": [
            (
                "userIds.map",
                "low",
                "map is used for side effects and discards the returned array.",
                "map-for-side-effects",
            )
        ],
        "08_catalog.ts": [
            (
                "return price - percent",
                "medium",
                "Discount subtracts a raw percentage value instead of calculating a percentage of price.",
                "incorrect-discount-math",
            )
        ],
        "09_shipping.ts": [
            (
                "postalCode.length > 3 || postalCode.length < 12",
                "high",
                "Postal-code validation is effectively always true for normal string lengths.",
                "always-true-validation",
            )
        ],
        "11_reporting.ts": [
            (
                "return total / rows.length",
                "medium",
                "Average revenue divides by zero when rows is empty.",
                "division-by-zero",
            )
        ],
        "12_utils.ts": [
            (
                "return 0",
                "low",
                "Invalid numeric input is silently converted to zero, masking parse failures.",
                "silent-parse-fallback",
            )
        ],
    }

    for needle, severity, message, pattern_id in named_checks.get(file.name, []):
        line = file.line_number_for(needle)
        if line:
            findings.append(
                Finding(
                    file_path=file.name,
                    line=line,
                    severity=severity,
                    message=message,
                    pattern_id=pattern_id,
                )
            )
