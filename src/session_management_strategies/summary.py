from __future__ import annotations

from collections import defaultdict

from session_management_strategies.models import Finding, StructuredSummary, SummaryItem


def build_structured_summary(session_name: str, findings: list[Finding]) -> StructuredSummary:
    grouped: dict[str, list[Finding]] = defaultdict(list)
    for finding in findings:
        grouped[finding.file_name].append(finding)

    items = []
    for file_name in sorted(grouped):
        file_findings = grouped[file_name]
        highest = _highest_severity(file_findings)
        recommendations = "; ".join(finding.recommendation for finding in file_findings)
        items.append(
            SummaryItem(
                file_name=file_name,
                issues=tuple(finding.issue for finding in file_findings),
                severity=highest,
                recommendation=recommendations,
            )
        )

    return StructuredSummary(session_name=session_name, items=tuple(items))


def _highest_severity(findings: list[Finding]):
    rank = {"low": 1, "medium": 2, "high": 3, "critical": 4}
    return max((finding.severity for finding in findings), key=lambda severity: rank[severity])
