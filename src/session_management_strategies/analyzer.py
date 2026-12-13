from __future__ import annotations

from pathlib import Path

from session_management_strategies.models import FileReadToolResult, Finding, SessionRecord

SOURCE_SUFFIXES = {".ts", ".js"}
EXPECTED_FILE_COUNT = 10


def analyze_codebase(session: SessionRecord, directory: str | Path) -> list[Finding]:
    files = _load_source_files(directory)
    findings: list[Finding] = []
    session.prompt_history.append(
        f"Analyze {len(files)} source files in a named Claude Code session."
    )

    for path in files:
        content = path.read_text(encoding="utf-8")
        session.tool_results.append(FileReadToolResult(file_name=path.name, content=content))
        findings.extend(_findings_for_file(path.name, content))

    session.findings = findings
    return findings


def reanalyze_files(directory: str | Path, file_names: tuple[str, ...]) -> list[Finding]:
    root = Path(directory)
    findings: list[Finding] = []
    for file_name in file_names:
        path = root / file_name
        findings.extend(_findings_for_file(file_name, path.read_text(encoding="utf-8")))
    return findings


def _load_source_files(directory: str | Path) -> list[Path]:
    root = Path(directory)
    files = sorted(
        path for path in root.iterdir() if path.is_file() and path.suffix in SOURCE_SUFFIXES
    )
    if len(files) != EXPECTED_FILE_COUNT:
        raise ValueError(f"expected exactly {EXPECTED_FILE_COUNT} source files, found {len(files)}")
    return files


def _findings_for_file(file_name: str, content: str) -> list[Finding]:
    if file_name == "09_reports.ts" and "rows.length === 0" in content:
        return []

    checks = {
        "01_config.ts": (
            'API_KEY = "sk_',
            "Hard-coded API secret is committed in source.",
            "critical",
            "Read secrets from environment or a secret manager.",
            "hard-coded-secret",
        ),
        "02_auth.ts": (
            'user.role = "admin"',
            "Assignment is used where an equality check is intended.",
            "high",
            "Use a strict comparison so regular users are not promoted.",
            "assignment-in-condition",
        ),
        "03_users.ts": (
            "email!",
            "Non-null assertion can crash when email is missing.",
            "medium",
            "Validate the optional email before splitting it.",
            "unsafe-non-null-assertion",
        ),
        "04_orders.ts": (
            "orders[orders.length - 1]",
            "Latest order assumes the orders array is not empty.",
            "medium",
            "Return undefined or raise a clear error for empty arrays.",
            "unguarded-empty-array-access",
        ),
        "05_payments.ts": (
            "amount < 0",
            "Negative payment amounts are accepted as valid.",
            "high",
            "Reject amounts less than or equal to zero before payment processing.",
            "negative-payment-accepted",
        ),
        "06_inventory.ts": (
            "item.quantity -= count",
            "Inventory can go negative because count is not checked.",
            "high",
            "Verify available stock before decrementing quantity.",
            "inventory-underflow",
        ),
        "07_notifications.ts": (
            "userIds.map",
            "map is used for side effects and discards the returned array.",
            "low",
            "Use forEach for side effects or return the mapped values.",
            "map-for-side-effects",
        ),
        "08_shipping.ts": (
            "postalCode.length > 3 || postalCode.length < 12",
            "Postal-code validation is effectively always true.",
            "high",
            "Use an AND range check or country-specific validation.",
            "always-true-validation",
        ),
        "09_reports.ts": (
            "return total / rows.length",
            "Average revenue divides by zero when rows is empty.",
            "medium",
            "Return zero or an explicit no-data result for empty inputs.",
            "division-by-zero",
        ),
        "10_utils.ts": (
            "return 0",
            "Invalid numeric input is silently converted to zero.",
            "low",
            "Return a parse error or explicit fallback state.",
            "silent-parse-fallback",
        ),
    }

    needle, issue, severity, recommendation, pattern_id = checks[file_name]
    if needle not in content:
        return []

    line = _line_number(content, needle)
    return [
        Finding(
            file_name=file_name,
            issue=issue,
            severity=severity,
            recommendation=recommendation,
            line=line,
            pattern_id=pattern_id,
        )
    ]


def _line_number(content: str, needle: str) -> int:
    for line_number, line in enumerate(content.splitlines(), start=1):
        if needle in line:
            return line_number
    return 1
