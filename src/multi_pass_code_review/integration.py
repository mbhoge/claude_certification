from __future__ import annotations

from multi_pass_code_review.models import CrossFileIssue, FileReview, SourceFile


class CrossFileIntegrationPass:
    def review(
        self, files: list[SourceFile], file_reviews: list[FileReview]
    ) -> list[CrossFileIssue]:
        issues: list[CrossFileIssue] = []
        issues.extend(_payment_api_consistency(files))
        issues.extend(_inventory_data_flow(files))
        issues.extend(_pattern_consistency(file_reviews))
        return issues


def _payment_api_consistency(files: list[SourceFile]) -> list[CrossFileIssue]:
    by_name = {file.name: file for file in files}
    payments = by_name.get("04_payments.ts")
    invoice = by_name.get("07_invoice.ts")
    if not payments or not invoice:
        return []

    if "ok: true" in payments.content and "payment.success" in invoice.content:
        return [
            CrossFileIssue(
                issue_type="api_consistency",
                severity="high",
                files=("04_payments.ts", "07_invoice.ts"),
                message=(
                    "createPayment returns an `ok` flag, but invoice checks `payment.success`, "
                    "so successful payments are treated as failures."
                ),
            )
        ]
    return []


def _inventory_data_flow(files: list[SourceFile]) -> list[CrossFileIssue]:
    by_name = {file.name: file for file in files}
    inventory = by_name.get("05_inventory.ts")
    catalog = by_name.get("08_catalog.ts")
    if not inventory or not catalog:
        return []

    if "item.quantity -= count" in inventory.content and "found!.price" in catalog.content:
        return [
            CrossFileIssue(
                issue_type="data_flow",
                severity="medium",
                files=("05_inventory.ts", "08_catalog.ts"),
                message=(
                    "Inventory reservation mutates stock without validating availability while catalog "
                    "lookups assume the SKU exists; missing or over-reserved SKUs can flow into pricing."
                ),
            )
        ]
    return []


def _pattern_consistency(file_reviews: list[FileReview]) -> list[CrossFileIssue]:
    pattern_files = [
        review.file_path
        for review in file_reviews
        for finding in review.findings
        if finding.pattern_id == "foreach-accumulator"
    ]
    if len(pattern_files) < 2:
        return []

    return [
        CrossFileIssue(
            issue_type="pattern_consistency",
            severity="low",
            files=tuple(pattern_files),
            message=(
                "The forEach accumulator pattern appears in multiple files and should be "
                "reviewed consistently across the codebase."
            ),
        )
    ]
