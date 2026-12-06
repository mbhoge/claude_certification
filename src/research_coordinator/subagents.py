from __future__ import annotations

import json
import os
from collections.abc import Callable

from anthropic import Anthropic

from research_coordinator.models import (
    SubagentKind,
    SubagentRequest,
    SubagentResult,
)
from research_coordinator.prompts import (
    DOCUMENT_ANALYSIS_SYSTEM_PROMPT,
    WEB_SEARCH_SYSTEM_PROMPT,
    build_subagent_prompt,
)

SubagentCallable = Callable[[SubagentRequest], SubagentResult]


class AnthropicSubagentRunner:
    def __init__(
        self,
        *,
        model: str = "claude-3-5-sonnet-latest",
        client: Anthropic | None = None,
    ) -> None:
        self.model = model
        self.client = client or Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    def run_web_search_subagent(self, request: SubagentRequest) -> SubagentResult:
        return self._run(SubagentKind.WEB_SEARCH, WEB_SEARCH_SYSTEM_PROMPT, request)

    def run_document_analysis_subagent(self, request: SubagentRequest) -> SubagentResult:
        return self._run(
            SubagentKind.DOCUMENT_ANALYSIS,
            DOCUMENT_ANALYSIS_SYSTEM_PROMPT,
            request,
        )

    def _run(
        self,
        kind: SubagentKind,
        system_prompt: str,
        request: SubagentRequest,
    ) -> SubagentResult:
        user_prompt = build_subagent_prompt(
            original_topic=request.original_topic,
            assigned_subtopic=request.assigned_subtopic.name,
            subtopic_description=request.assigned_subtopic.description,
            research_goal=request.research_goal,
            prior_findings=request.prior_findings,
            iteration=request.iteration,
            targeted_gap=request.targeted_gap,
        )
        response = self.client.messages.create(
            model=self.model,
            system=system_prompt,
            max_tokens=1200,
            temperature=0.2,
            messages=[{"role": "user", "content": user_prompt}],
        )
        text = _response_text(response)
        payload = json.loads(text)
        return SubagentResult(
            agent_kind=kind,
            assigned_subtopic=request.assigned_subtopic.name,
            findings=payload.get("findings", []),
            evidence_summary=payload.get("evidence_summary", ""),
            limitations=payload.get("limitations", []),
            unanswered_questions=payload.get("unanswered_questions", []),
            confidence=float(payload.get("confidence", 0.0)),
            iteration=request.iteration,
        )


class OfflineSubagentRunner:
    """Deterministic runner for local demos and tests without external calls."""

    def run_web_search_subagent(self, request: SubagentRequest) -> SubagentResult:
        subtopic = request.assigned_subtopic.name
        return SubagentResult(
            agent_kind=SubagentKind.WEB_SEARCH,
            assigned_subtopic=subtopic,
            findings=[
                f"{subtopic} has a distinct technology pathway within {request.original_topic}.",
                f"Current deployment and investment patterns shape the near-term role of {subtopic}.",
                f"Grid, infrastructure, or resource constraints affect how {subtopic} scales.",
            ],
            evidence_summary=(
                f"Offline web-search simulation using explicitly passed goal: {request.research_goal}"
            ),
            limitations=["Offline mode does not fetch live sources."],
            unanswered_questions=[],
            confidence=0.82,
            iteration=request.iteration,
        )

    def run_document_analysis_subagent(self, request: SubagentRequest) -> SubagentResult:
        subtopic = request.assigned_subtopic.name
        return SubagentResult(
            agent_kind=SubagentKind.DOCUMENT_ANALYSIS,
            assigned_subtopic=subtopic,
            findings=[
                f"{subtopic} should be assessed by mechanism, maturity, costs, and deployment barriers.",
                f"Lifecycle impact and system integration are central document-analysis dimensions for {subtopic}.",
                f"Open questions remain about long-term scalability and policy fit for {subtopic}.",
            ],
            evidence_summary=(
                "Offline document-analysis simulation with no shared memory beyond the request payload."
            ),
            limitations=["No external documents were supplied in offline mode."],
            unanswered_questions=["Which primary sources should be added for deeper verification?"],
            confidence=0.78,
            iteration=request.iteration,
        )


def _response_text(response: object) -> str:
    parts = getattr(response, "content", [])
    text_chunks: list[str] = []
    for part in parts:
        if getattr(part, "type", None) == "text":
            text_chunks.append(getattr(part, "text", ""))
    return "\n".join(text_chunks).strip()
