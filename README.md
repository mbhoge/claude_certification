# Claude Certification Preparation

Study repository for the **Claude Certified Architect – Foundations** exam (`CCAR-F`).

This repo captures the project objective from the linked Claude workspace, converts exam domains into practical notes, and tracks hands-on exercises such as hub-and-spoke multi-agent research coordination.

Claude project: [claude.ai/project/01a221ba-80eb-760d-b2a5-c2ced3a34c24](https://claude.ai/project/01a221ba-80eb-760d-b2a5-c2ced3a34c24)

## Project objective

Prepare for CCAR-F by focusing on the architectural decisions Anthropic tests most heavily:

- design agentic loops that stop on `end_turn` and continue on `tool_use`
- build hub-and-spoke coordinators that own decomposition, selection, aggregation, and refinement
- pass explicit context into isolated subagents
- configure Claude Code, MCP tools, prompts, and reliability patterns for production scenarios

The primary practice theme in this workspace is **Scenario 3: Multi-Agent Research System** — a coordinator that delegates to web-search and document-analysis spokes, then iterates until coverage is complete.

## Exam snapshot

| Item | Detail |
| --- | --- |
| Credential | Claude Certified Architect – Foundations |
| Exam code | CCAR-F |
| Items | 60 multiple-choice / multiple-response |
| Structure | 4 scenarios drawn from a bank of 6 |
| Time limit | 120 minutes |
| Passing score | Scaled 720 / 1000 |
| Validity | 12 months |

## Domain map

| Domain | Weight | Focus | Notes |
| --- | --- | --- | --- |
| 1. Agentic Architecture & Orchestration | 27% | Agentic loops, hub-and-spoke, subagent spawning, refinement | [Sessions & orchestration](notes/sessions-and-orchestration.md), [Hub-and-spoke coordinator](notes/hub-and-spoke-coordinator.md), [Subagent context passing](notes/subagent-context-passing.md), [Refinement loops & coverage](notes/refinement-loops-and-coverage.md) |
| 2. Tool Design & MCP Integration | 18% | MCP tools/resources, tool schemas, safe tool boundaries | [Exam domains overview](notes/exam-domains-overview.md) |
| 3. Claude Code Configuration & Workflows | 20% | CLAUDE.md, skills, plan mode, CI/CD agent workflows | [Exam domains overview](notes/exam-domains-overview.md) |
| 4. Prompt Engineering & Structured Output | 20% | JSON schemas, few-shot extraction, goal-based prompts | [Exam domains overview](notes/exam-domains-overview.md) |
| 5. Context Management & Reliability | 15% | Context budgets, handoffs, escalation, self-evaluation | [Sessions & orchestration](notes/sessions-and-orchestration.md), [Exam domains overview](notes/exam-domains-overview.md) |

## Study notes index

| Note | Why it matters for the exam | Link |
| --- | --- | --- |
| Exam domains overview | Blueprint, scenarios, and what each domain expects | [notes/exam-domains-overview.md](notes/exam-domains-overview.md) |
| Sessions and orchestration | Session resume/fork, SessionStore, and orchestration pattern comparisons | [notes/sessions-and-orchestration.md](notes/sessions-and-orchestration.md) |
| Hub-and-spoke coordinator | Coordinator ownership of decomposition, selection, aggregation, and routing | [notes/hub-and-spoke-coordinator.md](notes/hub-and-spoke-coordinator.md) |
| Subagent context passing | Isolation rules and explicit prompt packing | [notes/subagent-context-passing.md](notes/subagent-context-passing.md) |
| Refinement loops and coverage | Gap detection, targeted re-delegation, completeness checks | [notes/refinement-loops-and-coverage.md](notes/refinement-loops-and-coverage.md) |
| Practice: research coordinator | Hands-on benchmark for renewable-energy breadth coverage | [notes/practice-hub-spoke-research-coordinator.md](notes/practice-hub-spoke-research-coordinator.md) |

## Exam scenarios to rehearse

| Scenario | Primary domains | Practice focus |
| --- | --- | --- |
| Customer Support Resolution Agent | 1, 2, 5 | Tool gates, escalation handoffs, MCP backends |
| Code Generation with Claude Code | 3, 5 | CLAUDE.md, plan mode, workflow customization |
| Multi-Agent Research System | 1, 2, 5 | Coordinator + spokes + coverage loops |
| Developer Productivity with Claude | 2, 3, 1 | Built-in tools + MCP + orchestration judgment |
| Claude Code for Continuous Integration | 3, 4 | PR review prompts, false-positive control |
| Structured Data Extraction | 4, 5 | Schemas, validation, edge-case handling |

## Diagnostic rule for multi-agent failures

When output is incomplete, diagnose the **coordinator decomposition first**.

| Symptom | Likely root cause | Correct fix |
| --- | --- | --- |
| Report only covers solar and wind for renewable energy | Narrow coordinator decomposition | Expand subtopics before re-running spokes |
| Subagent answers are thin | Missing explicit context in spawn prompt | Pass topic, goal, prior findings, and output format |
| Two spokes return the same sources | Overlapping scopes | Partition by subtopic or source type |
| Synthesis looks fluent but misses assigned units | No coverage check | Require results-count == dispatched-count |
| Subagents call each other directly | Broken hub-and-spoke | Route every handoff through the coordinator |

## Recommended study path

1. Read [Exam domains overview](notes/exam-domains-overview.md).
2. Master Domain 1 with the orchestration notes in the table above.
3. Complete the [research coordinator practice](notes/practice-hub-spoke-research-coordinator.md).
4. Rehearse Scenario 3 until you can explain why incomplete coverage is a coordinator failure, not a spoke failure.
5. Expand notes for Domains 2–5 as you work through MCP, Claude Code, prompting, and reliability drills.

## Repository layout

```text
.
├── README.md
└── notes/
    ├── exam-domains-overview.md
    ├── sessions-and-orchestration.md
    ├── hub-and-spoke-coordinator.md
    ├── subagent-context-passing.md
    ├── refinement-loops-and-coverage.md
    └── practice-hub-spoke-research-coordinator.md
```

## Status

| Area | Status |
| --- | --- |
| Exam blueprint notes | In progress |
| Domain 1 orchestration notes | Added |
| Hands-on research coordinator practice | Added |
| Domains 2–5 deep notes | Seeded in overview; expand next |
