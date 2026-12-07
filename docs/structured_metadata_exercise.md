# Structured Metadata Exercise Documentation

The `structured_metadata_exercise` package models the CCAR-F context-passing pattern where a coordinator must preserve source metadata from research subagents through synthesis. The exercise is a Python equivalent of the Agent SDK prompt that uses `query()`, `allowedTools`, and `AgentDefinition`.

## Purpose

This exercise teaches the attribution failure pattern tested in the exam:

- if synthesis produces unsourced claims, check whether the coordinator stripped metadata
- every finding should separate content from metadata
- synthesis should receive the complete structured findings array
- independent web and document analysis spokes should run in parallel
- every final claim must cite a source URL and page number

## Agent SDK Concept Mapping

| Exam wording | Python equivalent in this exercise |
| --- | --- |
| `query()` call | `StructuredMetadataCoordinator.research()` |
| `allowedTools` includes `Agent` or `Task` | `CoordinatorConfig.allowed_tools` includes both `Agent` and `Task` |
| `AgentDefinition` | `SubagentDefinition` dataclass |
| Web search subagent | `WEB_SEARCH_AGENT` and `_offline_web_search_agent()` |
| Document analysis subagent | `DOCUMENT_ANALYSIS_AGENT` and `_offline_document_analysis_agent()` |
| Synthesis subagent | `synthesize_with_attribution()` |
| Multiple Task calls in one response | `spawn_research_subagents_parallel()` with two concurrent futures |

## Process Flow

```mermaid
flowchart TD
    userTopic["User topic"] --> coordinator["StructuredMetadataCoordinator.research"]
    coordinator --> configCheck["Validate Agent or Task in allowed_tools"]
    configCheck --> request["Build ResearchRequest"]
    request --> parallelFanout["spawn_research_subagents_parallel"]
    parallelFanout --> webAgent["Web search agent"]
    parallelFanout --> docAgent["Document analysis agent"]
    webAgent --> webFindings["Finding objects with URL metadata"]
    docAgent --> docFindings["Finding objects with document/page metadata"]
    webFindings --> merge["Merge complete findings array"]
    docFindings --> merge
    merge --> synthesis["synthesize_with_attribution"]
    synthesis --> validation["validate_attribution"]
    validation --> decision{"All claims attributed?"}
    decision -->|"Yes"| report["SynthesisReport"]
    decision -->|"No"| errors["Validation errors"]
```

## Module Map

| File | Responsibility |
| --- | --- |
| `src/structured_metadata_exercise/models.py` | Dataclass contracts for findings, subagent definitions, coordinator config, and synthesis reports. |
| `src/structured_metadata_exercise/definitions.py` | Agent definitions and default coordinator configuration. |
| `src/structured_metadata_exercise/coordinator.py` | Coordinator orchestration, Agent/Task gate, parallel fanout, and metadata-preserving handoff. |
| `src/structured_metadata_exercise/synthesis.py` | Synthesis report creation, citation validation, and report rendering. |
| `src/structured_metadata_exercise/demo.py` | Runnable offline demo. |
| `tests/test_structured_metadata_exercise.py` | Focused tests for spawning config, scoped tools, metadata preservation, validation, and parallelism. |

## Data Contracts

### Finding

`Finding` is the core context-passing object. It keeps content and metadata together.

| Field | Type | Purpose |
| --- | --- | --- |
| `claim` | `str` | Factual statement to synthesize. |
| `analysis` | `str` | Supporting interpretation or rationale. |
| `source_url` | `str` | Web URL or file URL for attribution. |
| `document_name` | `str` | Source title or document name. |
| `page_number` | `int` | Page or page-like reference, must be at least 1. |
| `confidence` | `float` | Confidence score from 0 to 1. |
| `retrieved_by` | `SubagentName` | Which subagent produced the finding. |

`Finding.__post_init__()` rejects missing claim, analysis, source URL, document name, invalid page number, and confidence outside `0..1`.

### CoordinatorConfig

`CoordinatorConfig` models the Agent SDK requirement that a coordinator must explicitly have subagent spawning access.

| Field | Purpose |
| --- | --- |
| `allowed_tools` | Must include `Agent` or `Task`. |
| `agents` | Named subagent definitions available to the coordinator. |

The default config includes both `Agent` and `Task` so it maps to current Claude Code naming and the exam alias.

### SynthesisReport

`SynthesisReport` stores final attributed claims and validation status.

| Field | Purpose |
| --- | --- |
| `topic` | Original topic. |
| `claims` | `SynthesisClaim` objects copied from complete findings. |
| `metadata_preserved` | `True` only when validation found no attribution gaps. |
| `validation_errors` | Missing URL, page, or document errors. |
| `is_fully_attributed` | Convenience property for validation success. |

## Subagent Definitions

| Subagent | Tools | Output responsibility |
| --- | --- | --- |
| `WEB_SEARCH_AGENT` | `WebSearch`, `WebFetch` | Return claims with source URLs and source titles. |
| `DOCUMENT_ANALYSIS_AGENT` | `Read`, `Grep`, `Glob` | Return analysis with document names and page numbers. |
| `SYNTHESIS_AGENT` | None | Use only the complete findings supplied by the coordinator. |

Subagents intentionally do not receive `Agent` or `Task`. This prevents recursive uncontrolled spawning and keeps all routing at the hub.

## Parallel Delegation

`spawn_research_subagents_parallel()` models two independent Task/Agent calls issued by the coordinator in one turn.

```text
web_future = executor.submit(web_search_agent, request)
doc_future = executor.submit(document_analysis_agent, request)
return web_future.result(), doc_future.result()
```

The coordinator waits for both results before synthesis. This matches the exam's latency-awareness requirement: independent research spokes should not be spawned sequentially.

## Metadata-Preserving Handoff

The coordinator never flattens findings to strings before synthesis.

```text
SubagentResult -> Finding -> SynthesisClaim -> SynthesisReport
```

The handoff keeps:

- claim
- analysis
- source URL
- document name
- page number
- confidence
- producing subagent

This is the key fix for the exam's attribution failure pattern.

## Attribution Validation

`validate_attribution()` checks every synthesized claim for:

| Required metadata | Validation rule |
| --- | --- |
| `source_url` | Must be non-empty. |
| `page_number` | Must be `>= 1`. |
| `document_name` | Must be non-empty. |

If any claim fails, the report records validation errors and `is_fully_attributed` becomes `False`.

## Run Commands

From the repository root:

```bash
PYTHONPATH=src ../.venv/bin/python -m structured_metadata_exercise.demo
```

Run the focused tests:

```bash
../.venv/bin/python -m pytest tests/test_structured_metadata_exercise.py
```

## Expected Demo Output

The demo prints a `Structured Metadata Report` where every claim includes a citation line with:

- document name
- page number
- source URL
- confidence
- `retrieved_by`

No claim should appear without a citation.

## Extension Points

| Goal | Extension point |
| --- | --- |
| Replace offline web data | Provide a custom `web_search_agent` callable to `StructuredMetadataCoordinator`. |
| Replace offline document data | Provide a custom `document_analysis_agent` callable. |
| Add stricter citation rules | Extend `validate_attribution()`. |
| Add JSON output | Add a renderer beside `render_report()`. |
| Map to literal Agent SDK code | Replace dataclass definitions with actual Agent SDK `AgentDefinition` and `query()` wiring. |

## Failure Diagnostics

| Symptom | Likely root cause | Fix |
| --- | --- | --- |
| Final report has claims without citations | Coordinator or synthesis stripped metadata. | Pass complete `Finding` objects to synthesis. |
| Coordinator cannot spawn spokes | `Agent` or `Task` missing from `allowed_tools`. | Add one or both to `CoordinatorConfig.allowed_tools`. |
| Web agent reads files | Tool boundary too broad. | Restrict web agent to search/fetch tools. |
| Document agent searches web | Tool boundary too broad. | Restrict document agent to read/grep/glob tools. |
| Research fanout is slow | Spokes were run sequentially. | Use parallel fanout for independent spokes. |

