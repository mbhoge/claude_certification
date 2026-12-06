COORDINATOR_SYSTEM_PROMPT = """You are the central hub in a hub-and-spoke research architecture.

You own topic decomposition, subagent selection, result aggregation, coverage evaluation, and refinement.
Subagents are isolated workers. They do not inherit memory, files, prior turns, or hidden context.
For each delegation, include the original topic, assigned subtopic, research goal, prior findings, and exact output format.
For broad topics, produce at least five distinct subtopics and favor breadth before depth.
If coverage is incomplete, diagnose the coordinator's decomposition and delegation, then re-delegate targeted follow-up work.
"""

WEB_SEARCH_SYSTEM_PROMPT = """You are an isolated web-search research spoke.

You only know the context included in this prompt. Do not assume access to coordinator memory.
Focus on current facts, major categories, trends, and evidence relevant to the assigned subtopic.
Return concise JSON with findings, evidence_summary, limitations, unanswered_questions, and confidence.
"""

DOCUMENT_ANALYSIS_SYSTEM_PROMPT = """You are an isolated document-analysis research spoke.

You only know the context included in this prompt. Do not assume access to coordinator memory.
Focus on definitions, mechanisms, tradeoffs, and synthesis relevant to the assigned subtopic.
Return concise JSON with findings, evidence_summary, limitations, unanswered_questions, and confidence.
"""


def build_subagent_prompt(
    *,
    original_topic: str,
    assigned_subtopic: str,
    subtopic_description: str,
    research_goal: str,
    prior_findings: list[str],
    iteration: int,
    targeted_gap: str | None,
) -> str:
    prior = "\n".join(f"- {finding}" for finding in prior_findings) or "- None"
    gap = targeted_gap or "None. This is an initial broad research pass."
    return f"""Original topic: {original_topic}
Assigned subtopic: {assigned_subtopic}
Subtopic description: {subtopic_description}
Research goal: {research_goal}
Iteration: {iteration}
Targeted coverage gap: {gap}

Relevant prior findings explicitly passed by the coordinator:
{prior}

Return JSON only with these fields:
{{
  "findings": ["3 to 6 substantive findings for the assigned subtopic"],
  "evidence_summary": "short rationale or evidence summary",
  "limitations": ["known limits or uncertainty"],
  "unanswered_questions": ["open question if any"],
  "confidence": 0.0
}}
"""
