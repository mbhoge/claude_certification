# Hub-and-Spoke Coordinator

Domain 1.2 / 1.3 focus note for CCAR-F.

## Core idea

The coordinator is the hub. Every subagent is a spoke. Subagents never talk to each other directly. The hub owns:

- task decomposition
- subagent selection
- explicit context packing
- result aggregation
- error handling
- iterative refinement

## Topology

```text
User
  |
Coordinator (plan + state + coverage check)
  |           |           |
Web Search  Doc Analysis  Synthesis / Report
  |           |           |
  +----- returns final message only -----+
```

## Coordinator jobs

| Job | Good looks like | Failure mode |
| --- | --- | --- |
| Decompose | Breadth-first subtopics that cover the full question | Narrow split that omits whole categories |
| Select | Call only the spokes the query needs | Always run the full pipeline |
| Partition | Distinct subtopic or source type per spoke | Duplicate sources and wasted spend |
| Aggregate | Combine findings, preserve citations, note gaps | Paste results without coverage check |
| Refine | Targeted follow-ups for missing/partial areas | One-shot dispatch and stop |
| Handle errors | Retry, reroute, or report the gap | Silent omission in a fluent report |

## Exam diagnostic

If the final report is incomplete even though each spoke “did its job,” blame the **coordinator decomposition**, not the spokes.

Canonical example:

- Topic: renewable energy technologies
- Bad split: solar + wind only
- Required breadth: solar, wind, geothermal, tidal, biomass, fusion

## Spawn requirements

| Requirement | Why |
| --- | --- |
| `Task` / `Agent` in coordinator `allowedTools` | Otherwise the hub cannot spawn |
| No recursive `Task`/`Agent` on spokes | Prevents uncontrolled fan-out |
| Multiple tool calls in one turn | Enables parallel research |
| Goal + quality criteria prompts | Better than brittle step lists |
| Explicit prior findings in prompt | Isolation means no inherited memory |

## When hub-and-spoke is worth it

| Fit | Anti-fit |
| --- | --- |
| Broad research with independent facets | Tightly coupled coding chains |
| Need observability of every handoff | Tiny one-fact lookups |
| Need coverage checks and re-delegation | Work that cannot be partitioned |

## Related notes

- [Sessions and orchestration](sessions-and-orchestration.md)
- [Subagent context passing](subagent-context-passing.md)
- [Refinement loops and coverage](refinement-loops-and-coverage.md)
- [Practice exercise](practice-hub-spoke-research-coordinator.md)
