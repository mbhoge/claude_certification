# Subagent Context Passing

Domain 1.3 note for CCAR-F.

## Isolation rule

Subagents start with a fresh context. They do **not** inherit:

- parent conversation history
- parent system prompt
- parent tool results
- parent memory across turns

They only receive what the coordinator explicitly puts in the spawn prompt, plus their own `AgentDefinition` configuration and allowed tools.

## What crosses the boundary

| Included | Not included |
| --- | --- |
| `AgentDefinition.prompt` | Parent conversation |
| Task/Agent prompt string | Parent system prompt |
| Declared tools / restrictions | Undeclared skills |
| Optional model / MCP / permission settings | Hidden shared memory |

## Prompt packing checklist

Every spoke prompt should include:

1. original research topic
2. assigned subtopic and scope boundary
3. research goal / quality bar
4. relevant prior findings from earlier agents
5. output schema
6. known constraints and open gaps

## Structured handoff format

Prefer content separated from metadata:

```json
{
  "task": "Extend findings on tidal energy.",
  "goal": "Return 4-6 sourced claims with limitations.",
  "prior_findings": [
    {
      "claim": "Tidal stream and tidal range are distinct pathways.",
      "source_url": "https://example.org/tidal",
      "source_title": "Marine energy primer",
      "confidence": "high"
    }
  ],
  "output_format": {
    "findings": ["string"],
    "evidence_summary": "string",
    "limitations": ["string"],
    "unanswered_questions": ["string"],
    "confidence": 0.0
  }
}
```

## Common exam traps

| Trap | Why it fails |
| --- | --- |
| “The doc agent already knows what web search found” | No shared memory |
| Passing only a one-line topic with no goal or format | Under-specified spawn |
| Mixing claims and citations into unstructured prose | Attribution gets lost |
| Expecting CLAUDE.md alone to carry task-specific priors | Project rules ≠ task briefing |

## Related notes

- [Hub-and-spoke coordinator](hub-and-spoke-coordinator.md)
- [Refinement loops and coverage](refinement-loops-and-coverage.md)
- [Practice exercise](practice-hub-spoke-research-coordinator.md)
