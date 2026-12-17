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
| Practice: Agent SDK hooks | Hands-on benchmark for PostToolUse normalization and PreToolUse policy enforcement | [src/agent_sdk_hooks](src/agent_sdk_hooks) |
| Practice: MCP scoping and env vars | Hands-on benchmark for project vs user MCP scope, `${GITHUB_TOKEN}` expansion, resources, and rich tool descriptions | [src/mcp_scoping](src/mcp_scoping) |
| Practice: MCP structured errors | Hands-on benchmark for error categories, retryability metadata, and recovery branching | [src/mcp_structured_errors](src/mcp_structured_errors) |
| Practice: multi-pass code review | Hands-on benchmark for attention dilution, per-file passes, and cross-file integration review | [src/multi_pass_code_review](src/multi_pass_code_review) |
| Practice: multi-tool agent loop | Hands-on benchmark for `stop_reason`-driven tool execution | [src/multi_tool_agent_loop](src/multi_tool_agent_loop) |
| Practice: research coordinator | Hands-on benchmark for renewable-energy breadth coverage | [notes/practice-hub-spoke-research-coordinator.md](notes/practice-hub-spoke-research-coordinator.md) |
| Practice: session management strategies | Hands-on benchmark for resume safety, stale context, and summary injection | [src/session_management_strategies](src/session_management_strategies) |
| Practice: sports shop tool trace | Hands-on benchmark for Grep/Glob/Edit with Bash denied and PreToolUse tool logging | [src/sports_shop_trace](src/sports_shop_trace) |
| Practice: spoke tool assignment | Hands-on benchmark for role-scoped tools, forced tool_choice, and least-privilege document loading | [src/spoke_tool_assignment](src/spoke_tool_assignment) |
| Practice: structured metadata passing | Hands-on benchmark for preserving attribution through synthesis | [src/structured_metadata_exercise](src/structured_metadata_exercise) |
| Practice: programmatic FinOps gate | Hands-on benchmark for deterministic refund prerequisites and handoff summaries | [src/programmatic_finops](src/programmatic_finops) |

## Exercise documentation

The `docs/` folder contains process-flow and implementation documentation for the hands-on exercises in `src/`.

| Exercise | Documentation | What it covers | Run command |
| --- | --- | --- | --- |
| Agent SDK hooks | [docs/agent_sdk_hooks.md](docs/agent_sdk_hooks.md) | PostToolUse data normalization, PreToolUse refund and AML policy enforcement, session-state updates, and blocked-operation diagnostics. | `PYTHONPATH=src ../.venv/bin/python -m agent_sdk_hooks.demo` |
| MCP scoping | [docs/mcp_scoping.md](docs/mcp_scoping.md) | Project `.mcp.json` vs user `~/.claude.json`, `${GITHUB_TOKEN}` expansion, schema resources, and enhanced tool descriptions. | `PYTHONPATH=src ../.venv/bin/python -m mcp_scoping.demo` |
| MCP structured errors | [docs/mcp_structured_errors.md](docs/mcp_structured_errors.md) | Structured tool errors, retryability metadata, empty-result success, and category-specific agent recovery. | `PYTHONPATH=src ../.venv/bin/python -m mcp_structured_errors.demo` |
| Multi-pass code review | [docs/multi_pass_code_review.md](docs/multi_pass_code_review.md) | Single-pass attention dilution, per-file local analysis, cross-file integration checks, and comparison metrics. | `PYTHONPATH=src ../.venv/bin/python -m multi_pass_code_review.demo` |
| Multi-tool agent loop | [docs/multi_tool_agent_loop.md](docs/multi_tool_agent_loop.md) | Claude API loop lifecycle, JSON Schema tools, `tool_use` handling, tool-result messages, `end_turn` completion, and safety cap diagnostics. | `PYTHONPATH=src ../.venv/bin/python -m multi_tool_agent_loop.demo` |
| Research coordinator | [docs/research_coordinator.md](docs/research_coordinator.md) | Hub-and-spoke flow, decomposition, subagent context passing, coverage scoring, iterative refinement, extension points, and failure diagnostics. | `PYTHONPATH=src ../.venv/bin/python -m research_coordinator.cli --topic "renewable energy technologies" --offline` |
| Session management strategies | [docs/session_management_strategies.md](docs/session_management_strategies.md) | Named sessions, stale resume after file changes, structured summary injection, and targeted fresh re-analysis. | `PYTHONPATH=src ../.venv/bin/python -m session_management_strategies.demo` |
| Sports shop tool trace | [docs/sports_shop_trace.md](docs/sports_shop_trace.md) | Bash-denied Claude Code lab, PreToolUse tool log, Grep callers, Glob tests, barrel aliases, and Edit uniqueness. | `PYTHONPATH=src ../.venv/bin/python -m sports_shop_trace.demo` |
| Spoke tool assignment | [docs/spoke_tool_assignment.md](docs/spoke_tool_assignment.md) | Role-scoped 4–5 tool sets, forced extract_metadata, scoped verify_fact, and constrained load_document. | `PYTHONPATH=src ../.venv/bin/python -m spoke_tool_assignment.demo` |
| Structured metadata exercise | [docs/structured_metadata_exercise.md](docs/structured_metadata_exercise.md) | Agent/Task spawning equivalent, scoped subagent definitions, structured metadata contracts, parallel fanout, attribution validation, and failure diagnostics. | `PYTHONPATH=src ../.venv/bin/python -m structured_metadata_exercise.demo` |
| Programmatic FinOps gate | [docs/programmatic_finops.md](docs/programmatic_finops.md) | Customer support tools, deterministic refund prerequisite gate, bypass testing, structured handoff, and multi-concern escalation diagnostics. | `PYTHONPATH=src ../.venv/bin/python -m programmatic_finops.demo` |

### Exercise process-flow focus

| Exercise | Primary CCAR-F pattern | Success signal |
| --- | --- | --- |
| `src/agent_sdk_hooks/` | PostToolUse normalizes data after execution; PreToolUse blocks unsafe actions before execution. | Mixed tool outputs become ISO dates and English statuses; denied refunds/transfers never execute. |
| `src/mcp_scoping/` | Team servers in `.mcp.json`, personal servers in `~/.claude.json`, resources + rich descriptions. | Project config uses `${GITHUB_TOKEN}`; schema resource is readable; `search_codebase` beats Grep for semantic queries. |
| `src/mcp_structured_errors/` | MCP-style tools return typed errors with retryability metadata. | Agent retries transient errors, fixes validation, escalates business issues, requests credentials, and does not retry empty success. |
| `src/multi_pass_code_review/` | Decompose large code reviews into local per-file passes plus a cross-file integration pass. | Multi-pass finds more issues, keeps depth consistent through the last file, and records single-pass contradiction artefacts. |
| `src/multi_tool_agent_loop/` | Agent loop continues on `tool_use` and stops on `end_turn`. | Stub scenario performs search, then calculation, then final answer before the safety cap. |
| `src/research_coordinator/` | Coordinator owns decomposition, delegation, aggregation, coverage evaluation, and re-delegation. | Renewable-energy reports cover solar, wind, geothermal, tidal, biomass, and fusion with 100% completeness. |
| `src/session_management_strategies/` | Resume named sessions only when file state has not diverged; use fresh summary injection after edits. | Resume gives stale advice for fixed files; fresh targeted re-analysis stays consistent. |
| `src/sports_shop_trace/` | Deny Bash; Grep callers, Glob tests, Edit changes; log tools via PreToolUse. | Offline workflow uses Grep→Glob→alias Grep→Edit; short Edit fails uniqueness on RefundHandler. |
| `src/spoke_tool_assignment/` | Give each agent 4–5 role-scoped tools; force mandatory first steps; constrain document loading. | End-to-end log uses all three agents with zero cross-role misuse. |
| `src/structured_metadata_exercise/` | Coordinator preserves structured metadata from research subagents through synthesis. | Every synthesized claim has source URL, document name, page number, confidence, and retrieving subagent. |
| `src/programmatic_finops/` | Tool handler enforces financial prerequisites independent of prompt behavior. | Direct refund attempts are blocked until `get_customer` verifies the customer in session state. |

### Verification

Run the focused Agent SDK hooks tests:

```bash
../.venv/bin/python -m pytest tests/test_agent_sdk_hooks.py
```

Run the focused MCP scoping tests:

```bash
../.venv/bin/python -m pytest tests/test_mcp_scoping.py
```

Run the focused MCP structured errors tests:

```bash
../.venv/bin/python -m pytest tests/test_mcp_structured_errors.py
```

Run the focused multi-pass code review tests:

```bash
../.venv/bin/python -m pytest tests/test_multi_pass_code_review.py
```

Run the focused multi-tool agent loop tests:

```bash
../.venv/bin/python -m pytest tests/test_multi_tool_agent_loop.py
```

Run the focused session management strategy tests:

```bash
../.venv/bin/python -m pytest tests/test_session_management_strategies.py
```

Run the focused sports shop tool trace tests:

```bash
../.venv/bin/python -m pytest tests/test_sports_shop_trace.py
```

Run the focused spoke tool assignment tests:

```bash
../.venv/bin/python -m pytest tests/test_spoke_tool_assignment.py
```

Run the focused structured metadata tests:

```bash
../.venv/bin/python -m pytest tests/test_structured_metadata_exercise.py
```

Run the focused programmatic FinOps tests:

```bash
../.venv/bin/python -m pytest tests/test_programmatic_finops.py
```

Run the research coordinator offline benchmark:

```bash
PYTHONPATH=src ../.venv/bin/python -m research_coordinator.cli --topic "renewable energy technologies" --offline
```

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
3. Complete the [Agent SDK hooks exercise](src/agent_sdk_hooks) to practice normalization and policy enforcement.
4. Complete the [MCP scoping exercise](src/mcp_scoping) to practice project vs user scope, env-var secrets, and resources.
5. Complete the [MCP structured errors exercise](src/mcp_structured_errors) to practice retryability-aware tool recovery.
6. Complete the [multi-pass code review exercise](src/multi_pass_code_review) to practice structural context decomposition.
7. Complete the [session management strategies exercise](src/session_management_strategies) to practice resume versus fresh-start decisions.
8. Complete the [spoke tool assignment exercise](src/spoke_tool_assignment) to practice role-scoped tools and forced tool_choice.
9. Complete the [sports shop tool trace](src/sports_shop_trace) to practice Grep/Glob/Edit with Bash denied and PreToolUse logging.
10. Complete the [multi-tool agent loop exercise](src/multi_tool_agent_loop) to practice `stop_reason`-driven tool execution.
11. Complete the [research coordinator practice](notes/practice-hub-spoke-research-coordinator.md).
12. Complete the [structured metadata exercise](src/structured_metadata_exercise) to practice attribution-preserving context passing.
13. Complete the [programmatic FinOps gate exercise](src/programmatic_finops) to practice deterministic prerequisite enforcement.
14. Rehearse Scenario 3 until you can explain why incomplete coverage is a coordinator failure, not a spoke failure.
15. Expand notes for Domains 2–5 as you work through MCP, Claude Code, prompting, and reliability drills.

## Repository layout

```text
.
├── README.md
├── .mcp.json
├── sports-shop/
├── docs/
│   ├── agent_sdk_hooks.md
│   ├── mcp_scoping.md
│   ├── mcp_structured_errors.md
│   ├── multi_pass_code_review.md
│   ├── multi_tool_agent_loop.md
│   ├── programmatic_finops.md
│   ├── research_coordinator.md
│   ├── session_management_strategies.md
│   ├── sports_shop_trace.md
│   ├── spoke_tool_assignment.md
│   └── structured_metadata_exercise.md
├── src/
│   ├── agent_sdk_hooks/
│   ├── mcp_scoping/
│   ├── mcp_structured_errors/
│   ├── multi_pass_code_review/
│   ├── multi_tool_agent_loop/
│   ├── programmatic_finops/
│   ├── research_coordinator/
│   ├── session_management_strategies/
│   ├── sports_shop_trace/
│   ├── spoke_tool_assignment/
│   └── structured_metadata_exercise/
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
| Agent SDK hooks normalization and policy practice | Added |
| MCP scoping and environment-variable practice | Added |
| MCP structured errors practice | Added |
| Multi-pass code review practice | Added |
| Multi-tool agent loop practice | Added |
| Session management strategies practice | Added |
| Sports shop Grep/Glob/Edit trace practice | Added |
| Spoke tool assignment practice | Added |
| Hands-on research coordinator practice | Added |
| Structured metadata context-passing practice | Added |
| Programmatic FinOps prerequisite gate practice | Added |
| Process-flow documentation for exercises | Added |
| Domains 2–5 deep notes | Seeded in overview; expand next |
