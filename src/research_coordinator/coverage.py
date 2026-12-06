from __future__ import annotations

from collections import defaultdict

from research_coordinator.models import (
    CoverageAssessment,
    CoverageLevel,
    CoverageStatus,
    SubagentKind,
    SubagentResult,
    Subtopic,
)


MIN_FINDINGS_FOR_WELL_COVERED = 4
MIN_AGENT_TYPES_FOR_WELL_COVERED = 2


def evaluate_coverage(
    subtopics: list[Subtopic],
    results: list[SubagentResult],
    *,
    threshold: float = 1.0,
) -> CoverageAssessment:
    by_subtopic: dict[str, list[SubagentResult]] = defaultdict(list)
    for result in results:
        by_subtopic[_key(result.assigned_subtopic)].append(result)

    statuses = [
        _status_for_subtopic(subtopic, by_subtopic.get(_key(subtopic.name), []))
        for subtopic in subtopics
    ]
    well_covered_count = sum(
        1 for status in statuses if status.level == CoverageLevel.WELL_COVERED
    )
    completeness = well_covered_count / len(statuses) if statuses else 1.0
    return CoverageAssessment(
        statuses=statuses,
        completeness=completeness,
        sufficient=completeness >= threshold,
    )


def findings_for_subtopic(
    results: list[SubagentResult],
    subtopic_name: str,
) -> list[str]:
    findings: list[str] = []
    for result in results:
        if _key(result.assigned_subtopic) == _key(subtopic_name):
            findings.extend(result.findings)
    return findings


def _status_for_subtopic(
    subtopic: Subtopic,
    results: list[SubagentResult],
) -> CoverageStatus:
    if not results:
        return CoverageStatus(
            subtopic=subtopic.name,
            level=CoverageLevel.MISSING,
            reason="No subagent returned findings for this required subtopic.",
        )

    agent_types: set[SubagentKind] = {result.agent_kind for result in results}
    finding_count = sum(len(result.findings) for result in results)
    contributing_agents = sorted(agent_types, key=lambda value: value.value)

    if (
        finding_count >= MIN_FINDINGS_FOR_WELL_COVERED
        and len(agent_types) >= MIN_AGENT_TYPES_FOR_WELL_COVERED
    ):
        return CoverageStatus(
            subtopic=subtopic.name,
            level=CoverageLevel.WELL_COVERED,
            reason=(
                f"{finding_count} findings from {len(agent_types)} isolated subagent types."
            ),
            contributing_agents=contributing_agents,
            finding_count=finding_count,
        )

    return CoverageStatus(
        subtopic=subtopic.name,
        level=CoverageLevel.PARTIAL,
        reason=(
            f"Only {finding_count} findings from {len(agent_types)} subagent type(s); "
            "needs broader corroboration."
        ),
        contributing_agents=contributing_agents,
        finding_count=finding_count,
    )


def _key(value: str) -> str:
    return value.strip().casefold()
