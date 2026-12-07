from __future__ import annotations

from structured_metadata_exercise.models import (
    Finding,
    SynthesisClaim,
    SynthesisReport,
)


def synthesize_with_attribution(
    *,
    topic: str,
    findings: tuple[Finding, ...],
) -> SynthesisReport:
    """Create a report only from complete Finding objects and validate citations."""
    claims = tuple(SynthesisClaim.from_finding(finding) for finding in findings)
    validation_errors = validate_attribution(claims)
    return SynthesisReport(
        topic=topic,
        claims=claims,
        metadata_preserved=not validation_errors,
        validation_errors=tuple(validation_errors),
    )


def validate_attribution(claims: tuple[SynthesisClaim, ...]) -> list[str]:
    errors: list[str] = []
    for index, claim in enumerate(claims, start=1):
        if not claim.source_url.strip():
            errors.append(f"Claim {index} is missing source_url.")
        if claim.page_number < 1:
            errors.append(f"Claim {index} is missing a valid page_number.")
        if not claim.document_name.strip():
            errors.append(f"Claim {index} is missing document_name.")
    return errors


def render_report(report: SynthesisReport) -> str:
    lines = [f"# Structured Metadata Report: {report.topic}", ""]
    for claim in report.claims:
        lines.append(f"- {claim.claim}")
        lines.append(
            "  Citation: "
            f"{claim.document_name}, page {claim.page_number}, "
            f"{claim.source_url}, confidence {claim.confidence:.0%}, "
            f"retrieved_by={claim.retrieved_by.value}"
        )
    if report.validation_errors:
        lines.append("")
        lines.append("## Validation Errors")
        lines.extend(f"- {error}" for error in report.validation_errors)
    return "\n".join(lines)
