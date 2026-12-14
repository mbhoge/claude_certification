# Spoke Tool Assignment Documentation

The `spoke_tool_assignment` exercise models least-privilege tool distribution across a three-agent research system. Each agent receives a small role-scoped tool set instead of sharing an overloaded pool of 18 tools.

## Purpose

This exercise teaches the CCAR-F tool-distribution pattern:

- each agent gets 4–5 tools scoped to its role
- scoped cross-role tools handle the simple case without coordinator round trips
- `tool_choice` forced selection can enforce mandatory first steps
- constrained tools apply least privilege better than generic fetch tools
- end-to-end logs must show zero cross-role tool misuse

## Process Flow

```mermaid
flowchart TD
    query["Research query"] --> coordinator["ToolDistributionCoordinator"]
    coordinator --> web["web_search agent"]
    coordinator --> docs["document_analysis agent"]
    coordinator --> synth["synthesis agent"]
    web --> webTools["5 web tools only"]
    docs --> forced["Forced extract_metadata"]
    forced --> auto["tool_choice auto"]
    auto --> loadDoc["Constrained load_document"]
    synth --> verify["Scoped verify_fact"]
    synth --> compile["compile_report"]
```

## Module Map

| File | Responsibility |
| --- | --- |
| `src/spoke_tool_assignment/models.py` | Agent roles, tool definitions, `tool_choice` configs, call logs, and run results. |
| `src/spoke_tool_assignment/tools.py` | Tool schemas/handlers, including `load_document` URL validation and scoped `verify_fact`. |
| `src/spoke_tool_assignment/agents.py` | Three agent configs with disjoint 5-tool sets and forced first-call policy. |
| `src/spoke_tool_assignment/runtime.py` | Offline runners that enforce assigned tools and record misuse. |
| `src/spoke_tool_assignment/coordinator.py` | End-to-end multi-agent query that needs all three roles. |
| `src/spoke_tool_assignment/demo.py` | Prints the distribution table and call log. |
| `tests/test_spoke_tool_assignment.py` | Focused tests for disjoint sets, forced selection, validation, and misuse prevention. |

## Agent Tool Distribution

| Agent | Tools | Count |
| --- | --- | --- |
| `web_search` | `search_web`, `fetch_search_result`, `rank_sources`, `filter_by_recency`, `summarize_serp` | 5 |
| `document_analysis` | `extract_metadata`, `load_document`, `extract_passages`, `summarize_document`, `cite_pages` | 5 |
| `synthesis` | `compile_report`, `verify_fact`, `merge_citations`, `score_confidence`, `format_executive_summary` | 5 |

Exclusive tools do not overlap across agents. The only scoped cross-role capability is `verify_fact` on synthesis for simple single-source lookups.

## `tool_choice` Modes

| Mode | Meaning | Used here |
| --- | --- | --- |
| `auto` | Model may choose any allowed tool or answer directly. | Document-analysis calls after the first one. |
| `any` | Model must call some tool. | Documented for exam contrast. |
| Forced selection | Model must call one specific tool. | First document-analysis call forces `extract_metadata`. |

Document analysis starts with:

```json
{"type": "tool", "name": "extract_metadata"}
```

Later document-analysis calls switch to `"auto"`.

## Constrained `load_document`

`load_document` replaces a generic `fetch_url` tool. It accepts only:

- document extensions: `.pdf`, `.docx`, `.html`, `.htm`, `.md`, `.txt`
- trusted document domains: `docs.example.com`, `policy.example.org`, `reports.example.gov`

Non-document URLs are rejected with a clear validation error.

## Scoped `verify_fact`

Synthesis may call `verify_fact` for simple single-source checks against spoke evidence. Multi-source verification returns `escalate_to_coordinator: true` so complex cases stay with the hub.

## Run Commands

From the repository root:

```bash
PYTHONPATH=src ../.venv/bin/python -m spoke_tool_assignment.demo
```

Run focused tests:

```bash
../.venv/bin/python -m pytest tests/test_spoke_tool_assignment.py
```

## Failure Diagnostics

| Symptom | Likely root cause | Fix |
| --- | --- | --- |
| Agent calls a tool from another role | Tool sets are shared or oversized. | Keep each role at 4–5 exclusive tools. |
| Document analysis skips metadata extraction | First call uses `auto` instead of forced selection. | Force `extract_metadata` on the first call. |
| Synthesis runs its own web search | Cross-role tools were added to synthesis. | Keep search tools only on the web agent; use scoped `verify_fact` for simple checks. |
| Document agent fetches arbitrary pages | Generic `fetch_url` is still available. | Use `load_document` with extension/domain validation. |
| End-to-end log shows misuse | Runtime does not enforce assigned tool names. | Reject out-of-set tool calls and record misuse. |
