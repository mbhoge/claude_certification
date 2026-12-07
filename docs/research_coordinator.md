# Research Coordinator Documentation

The `research_coordinator` exercise models a hub-and-spoke research system for CCAR-F Scenario 3. It accepts a broad topic, decomposes it into broad subtopics, delegates each subtopic to isolated research spokes, aggregates the findings, evaluates coverage, and re-delegates gaps until coverage is sufficient or the iteration limit is reached.

## Purpose

This exercise teaches the coordinator responsibilities tested in Domain 1:

- own broad task decomposition
- pass complete context to isolated subagents
- aggregate all spoke results at the hub
- evaluate coverage before producing the final report
- trace missing coverage back to coordinator decomposition and delegation

## Process Flow

```mermaid
flowchart TD
    userTopic["User topic"] --> coordinator["ResearchCoordinator.research"]
    coordinator --> decompose["decompose_topic"]
    decompose --> subtopics["Subtopics"]
    subtopics --> delegate["Delegate iteration"]
    delegate --> webAgent["Web search subagent"]
    delegate --> docAgent["Document analysis subagent"]
    webAgent --> aggregate["Aggregate SubagentResult objects"]
    docAgent --> aggregate
    aggregate --> coverage["evaluate_coverage"]
    coverage --> decision{"Coverage sufficient?"}
    decision -->|"Yes"| report["ResearchReport"]
    decision -->|"No"| gaps["Partial or missing subtopics"]
    gaps --> followUp["Targeted follow-up requests"]
    followUp --> delegate
```

## Module Map

| File | Responsibility |
| --- | --- |
| `src/research_coordinator/models.py` | Pydantic data contracts for subtopics, subagent requests/results, coverage, iteration history, and final report. |
| `src/research_coordinator/decomposition.py` | Broad-first topic decomposition, including deterministic renewable-energy benchmark coverage. |
| `src/research_coordinator/prompts.py` | Coordinator and spoke prompt contracts, plus prompt packing for subagent calls. |
| `src/research_coordinator/subagents.py` | Anthropic-backed and offline deterministic subagent runners. |
| `src/research_coordinator/coverage.py` | Coverage scoring for well-covered, partial, and missing subtopics. |
| `src/research_coordinator/coordinator.py` | Hub orchestration: decompose, dispatch, aggregate, evaluate, refine, and report. |
| `src/research_coordinator/cli.py` | Command-line entrypoint for online or offline runs. |

## Data Contracts

| Model | Key fields | Purpose |
| --- | --- | --- |
| `Subtopic` | `name`, `description`, `required` | Unit of work produced by decomposition. |
| `SubagentRequest` | `original_topic`, `assigned_subtopic`, `research_goal`, `prior_findings`, `iteration`, `targeted_gap` | Complete context sent to each isolated spoke. |
| `SubagentResult` | `agent_kind`, `assigned_subtopic`, `findings`, `evidence_summary`, `limitations`, `confidence` | Structured result returned by one spoke. |
| `CoverageStatus` | `subtopic`, `level`, `reason`, `contributing_agents`, `finding_count` | Per-subtopic coverage diagnosis. |
| `CoverageAssessment` | `statuses`, `completeness`, `sufficient` | Global coverage decision and gap list. |
| `ResearchReport` | `topic`, `subtopics`, `results`, `coverage`, `iteration_history`, `summary` | Final structured report. |

## Decomposition Behavior

`decompose_topic()` is deliberately broad-first. For `renewable energy technologies`, it always returns the exam benchmark set:

| Required subtopic | Why it matters |
| --- | --- |
| `solar` | Common renewable category that must not crowd out others. |
| `wind` | Common renewable category that often appears in narrow decompositions. |
| `geothermal` | Tests breadth beyond solar/wind. |
| `tidal` | Tests marine-energy coverage. |
| `biomass` | Tests dispatchable renewable fuels and feedstocks. |
| `fusion` | Tests future clean-energy research category coverage. |

For generic topics, decomposition returns six broad lenses: foundations, technology landscape, economics and markets, policy and governance, environmental and social impacts, and future research directions.

## Subagent Context Passing

Each spoke receives a complete `SubagentRequest`. The request includes:

- original topic
- assigned subtopic and description
- research goal
- prior findings for that subtopic
- iteration number
- targeted gap reason, when refinement is running

This is the key CCAR-F point: subagents are isolated and do not inherit coordinator context. If a spoke produces weak results, first check whether the coordinator packed enough context into the request.

## Coverage Rules

`evaluate_coverage()` groups all `SubagentResult` objects by subtopic and scores each required subtopic.

| Status | Rule |
| --- | --- |
| `well_covered` | At least 4 findings from at least 2 subagent types. |
| `partial` | Some findings exist, but there are too few findings or too few agent types. |
| `missing` | No subagent returned findings for the required subtopic. |

Completeness is the percentage of required subtopics marked `well_covered`.

## Iterative Refinement

The coordinator runs up to `max_iterations`.

1. Start with all decomposed subtopics.
2. Delegate each subtopic to both spokes.
3. Evaluate coverage.
4. If coverage is sufficient, stop.
5. If not, build a targeted subtopic list from partial and missing statuses.
6. Pass prior findings and gap reasons into the next iteration.

Only the coordinator decides whether to re-delegate. Subagents do not call each other and do not decide global completeness.

## Run Commands

From the repository root:

```bash
PYTHONPATH=src ../.venv/bin/python -m research_coordinator.cli --topic "renewable energy technologies" --offline
```

With an Anthropic API key available:

```bash
export ANTHROPIC_API_KEY="your-api-key"
PYTHONPATH=src ../.venv/bin/python -m research_coordinator.cli --topic "renewable energy technologies"
```

## Expected Offline Output

The offline runner should produce a report with:

- sections for solar, wind, geothermal, tidal, biomass, and fusion
- coverage completeness of `100%`
- coverage status `well_covered` for each required subtopic
- iteration history showing the delegated subtopics and remaining gaps

## Extension Points

| Goal | Extension point |
| --- | --- |
| Add real web search | Replace `OfflineSubagentRunner.run_web_search_subagent`. |
| Add document ingestion | Replace `OfflineSubagentRunner.run_document_analysis_subagent`. |
| Tune coverage strictness | Change `MIN_FINDINGS_FOR_WELL_COVERED` or `MIN_AGENT_TYPES_FOR_WELL_COVERED`. |
| Add topic-specific decomposition | Extend `decompose_topic()`. |
| Change output format | Update `ResearchReport` and `_build_summary()`. |

## Failure Diagnostics

| Symptom | Likely root cause | Fix |
| --- | --- | --- |
| Report covers only solar and wind | Coordinator decomposition is too narrow. | Expand subtopic list before delegation. |
| A spoke ignores prior findings | Coordinator did not pass them explicitly. | Include prior findings in `SubagentRequest`. |
| Fluent report misses a required subtopic | Coverage check is missing or ignored. | Enforce `coverage.sufficient` before final answer. |
| Repeated findings across spokes | Subtopic or source scope is too broad. | Partition scope more clearly. |
| Subagent tries to coordinate | Hub-and-spoke boundary is broken. | Route all decisions through `ResearchCoordinator`. |

