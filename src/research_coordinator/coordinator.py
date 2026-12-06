from __future__ import annotations

from collections.abc import Callable

from research_coordinator.coverage import evaluate_coverage, findings_for_subtopic
from research_coordinator.decomposition import decompose_topic
from research_coordinator.models import (
    CoverageAssessment,
    IterationRecord,
    ResearchReport,
    SubagentRequest,
    SubagentResult,
    Subtopic,
)
from research_coordinator.subagents import (
    AnthropicSubagentRunner,
    OfflineSubagentRunner,
    SubagentCallable,
)


class ResearchCoordinator:
    def __init__(
        self,
        *,
        web_subagent: SubagentCallable | None = None,
        document_subagent: SubagentCallable | None = None,
        max_iterations: int = 3,
        coverage_threshold: float = 1.0,
    ) -> None:
        self.max_iterations = max_iterations
        self.coverage_threshold = coverage_threshold

        if web_subagent is None or document_subagent is None:
            runner = AnthropicSubagentRunner()
            web_subagent = web_subagent or runner.run_web_search_subagent
            document_subagent = (
                document_subagent or runner.run_document_analysis_subagent
            )

        self.web_subagent = web_subagent
        self.document_subagent = document_subagent

    @classmethod
    def offline(
        cls,
        *,
        max_iterations: int = 3,
        coverage_threshold: float = 1.0,
    ) -> "ResearchCoordinator":
        runner = OfflineSubagentRunner()
        return cls(
            web_subagent=runner.run_web_search_subagent,
            document_subagent=runner.run_document_analysis_subagent,
            max_iterations=max_iterations,
            coverage_threshold=coverage_threshold,
        )

    def research(self, topic: str) -> ResearchReport:
        research_goal = (
            f"Produce a broad, balanced research report on {topic} with explicit "
            "coverage assessment and gap remediation."
        )
        subtopics = decompose_topic(topic)
        results: list[SubagentResult] = []
        iteration_history: list[IterationRecord] = []
        coverage = evaluate_coverage(
            subtopics,
            results,
            threshold=self.coverage_threshold,
        )

        delegated_subtopics = subtopics
        for iteration in range(1, self.max_iterations + 1):
            new_results = self._delegate_iteration(
                topic=topic,
                research_goal=research_goal,
                subtopics=delegated_subtopics,
                existing_results=results,
                coverage=coverage,
                iteration=iteration,
            )
            results.extend(new_results)
            coverage = evaluate_coverage(
                subtopics,
                results,
                threshold=self.coverage_threshold,
            )
            gaps = coverage.gaps
            iteration_history.append(
                IterationRecord(
                    iteration=iteration,
                    delegated_subtopics=[subtopic.name for subtopic in delegated_subtopics],
                    gap_subtopics=[gap.subtopic for gap in gaps],
                    completeness=coverage.completeness,
                )
            )
            if coverage.sufficient:
                break

            delegated_subtopics = [
                subtopic
                for subtopic in subtopics
                if any(gap.subtopic == subtopic.name for gap in gaps)
            ]

        return ResearchReport(
            topic=topic,
            research_goal=research_goal,
            subtopics=subtopics,
            results=results,
            coverage=coverage,
            iteration_history=iteration_history,
            summary=self._build_summary(topic, subtopics, results, coverage),
        )

    def _delegate_iteration(
        self,
        *,
        topic: str,
        research_goal: str,
        subtopics: list[Subtopic],
        existing_results: list[SubagentResult],
        coverage: CoverageAssessment,
        iteration: int,
    ) -> list[SubagentResult]:
        iteration_results: list[SubagentResult] = []
        gap_reasons = {gap.subtopic: gap.reason for gap in coverage.gaps}

        for subtopic in subtopics:
            prior_findings = findings_for_subtopic(existing_results, subtopic.name)
            targeted_gap = gap_reasons.get(subtopic.name)
            request = SubagentRequest(
                original_topic=topic,
                assigned_subtopic=subtopic,
                research_goal=research_goal,
                prior_findings=prior_findings,
                iteration=iteration,
                targeted_gap=targeted_gap,
            )
            iteration_results.append(self.web_subagent(request))
            iteration_results.append(self.document_subagent(request))

        return iteration_results

    def _build_summary(
        self,
        topic: str,
        subtopics: list[Subtopic],
        results: list[SubagentResult],
        coverage: CoverageAssessment,
    ) -> str:
        lines = [
            f"Research report for: {topic}",
            f"Coverage completeness: {coverage.completeness:.0%}",
            "",
        ]
        for subtopic in subtopics:
            findings = findings_for_subtopic(results, subtopic.name)
            lines.append(f"## {subtopic.name.title()}")
            if findings:
                lines.extend(f"- {finding}" for finding in findings[:6])
            else:
                lines.append("- No findings were collected.")
            lines.append("")

        lines.append("## Coverage Assessment")
        for status in coverage.statuses:
            lines.append(f"- {status.subtopic}: {status.level.value} ({status.reason})")
        return "\n".join(lines).strip()
