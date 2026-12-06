# Exam Domains Overview

Claude Certified Architect – Foundations (`CCAR-F`) validates architectural judgment across Claude Code, the Claude Agent SDK, the Claude API, and MCP.

## Blueprint weights

| Domain | Weight | What you must demonstrate |
| --- | --- | --- |
| Agentic Architecture & Orchestration | 27% | Agentic loops, coordinator-subagent systems, spawning, refinement |
| Tool Design & MCP Integration | 18% | Tool schemas, MCP resources/tools, safe capability boundaries |
| Claude Code Configuration & Workflows | 20% | CLAUDE.md, skills, slash commands, plan mode, CI agents |
| Prompt Engineering & Structured Output | 20% | Reliable schemas, extraction patterns, goal-based prompts |
| Context Management & Reliability | 15% | Context budgets, handoffs, escalation, evaluation loops |

## Scenario bank

The exam presents 4 of these 6 scenarios:

| # | Scenario | Primary domains |
| --- | --- | --- |
| 1 | Customer Support Resolution Agent | 1, 2, 5 |
| 2 | Code Generation with Claude Code | 3, 5 |
| 3 | Multi-Agent Research System | 1, 2, 5 |
| 4 | Developer Productivity with Claude | 2, 3, 1 |
| 5 | Claude Code for Continuous Integration | 3, 4 |
| 6 | Structured Data Extraction | 4, 5 |

## Domain 1 priorities

| Task statement | Exam signal |
| --- | --- |
| 1.1 Agentic loops | Continue on `tool_use`, stop on `end_turn`; do not parse free text as a stop signal |
| 1.2 Coordinator-subagent patterns | Hub-and-spoke only; coordinator owns routing and aggregation |
| 1.3 Invocation and context passing | Explicit prompt context; `Task`/`Agent` in `allowedTools`; parallel spawn in one turn |
| 1.4 Enforcement and handoff | Hooks/gates for compliance; structured escalation packets |
| 1.5 Hooks | Intercept tool calls/results for normalization and policy |

## Domain 2–5 seed checklist

| Domain | Checklist item | Pass criteria |
| --- | --- | --- |
| 2 | MCP tool design | Clear schemas, least privilege, deterministic side-effect labeling |
| 2 | Resource vs tool choice | Resources for readable state; tools for actions |
| 3 | CLAUDE.md | Team conventions and project constraints are discoverable |
| 3 | Plan mode | Prefer planning for ambiguous or high-blast-radius changes |
| 4 | Structured output | Schema + examples beat unconstrained prose |
| 4 | Goal-based prompts | Objective, quality bar, output format, boundaries |
| 5 | Context budgets | Compress via subagents; pass references/artifacts when needed |
| 5 | Reliability | Escalate with evidence; avoid silent gaps |

## Linked deep notes

| Topic | Link |
| --- | --- |
| Sessions and orchestration patterns | [sessions-and-orchestration.md](sessions-and-orchestration.md) |
| Hub-and-spoke coordinator design | [hub-and-spoke-coordinator.md](hub-and-spoke-coordinator.md) |
| Explicit subagent context | [subagent-context-passing.md](subagent-context-passing.md) |
| Coverage and refinement loops | [refinement-loops-and-coverage.md](refinement-loops-and-coverage.md) |
| Hands-on practice exercise | [practice-hub-spoke-research-coordinator.md](practice-hub-spoke-research-coordinator.md) |
