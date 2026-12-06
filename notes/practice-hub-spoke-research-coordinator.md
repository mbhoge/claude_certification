# Practice: Hub-and-Spoke Research Coordinator

Hands-on exercise aligned to CCAR-F Scenario 3 (Multi-Agent Research System) and Domain 1 task statements 1.2 / 1.3.

## Learning goals

| Goal | Exam link |
| --- | --- |
| Centralize communication through a coordinator | Hub-and-spoke ownership |
| Pass every needed context explicitly | Subagent isolation |
| Decompose broadly enough to avoid missed categories | Narrow-decomposition failure pattern |
| Detect and fill coverage gaps | Iterative refinement |
| Trace incomplete output to coordinator design | Correct diagnostic approach |

## Exercise requirements

1. Create a coordinator that accepts a broad research topic.
2. Decompose into at least 5 distinct subtopics covering full breadth.
3. Spawn two spokes:
   - web search
   - document analysis
4. Pass original topic, assigned subtopic, research goal, and prior findings in every spoke prompt.
5. Aggregate results and score coverage.
6. Re-delegate for partial/missing subtopics until coverage is sufficient or max iterations is reached.
7. Validate with topic: `renewable energy technologies`.

## Required benchmark coverage

| Subtopic | Must appear in final report |
| --- | --- |
| solar | Yes |
| wind | Yes |
| geothermal | Yes |
| tidal | Yes |
| biomass | Yes |
| fusion | Yes |

Target: 100% completeness.

## Local practice project

A working Python Anthropic SDK implementation lives beside this certification repo in the prep workspace:

```text
../src/research_coordinator/
  coordinator.py
  decomposition.py
  subagents.py
  coverage.py
  prompts.py
  cli.py
```

Run offline:

```bash
cd ..
source .venv/bin/activate
research-coordinator --topic "renewable energy technologies" --offline
```

Run tests:

```bash
cd ..
source .venv/bin/activate
pytest
```

## Self-check rubric

| Check | Pass criteria |
| --- | --- |
| Coordinator role | System prompt defines hub ownership of decompose/select/aggregate/refine |
| Breadth | Renewable-energy decomposition includes all six required types |
| Isolation | Each spoke call packs full context; no shared memory assumptions |
| Aggregation | Combined results produce an explicit coverage map |
| Refinement | Gaps trigger targeted follow-ups, not blind full reruns |
| Diagnosis | Incomplete breadth is attributed to coordinator decomposition |

## Related notes

- [Hub-and-spoke coordinator](hub-and-spoke-coordinator.md)
- [Subagent context passing](subagent-context-passing.md)
- [Refinement loops and coverage](refinement-loops-and-coverage.md)
- [Sessions and orchestration](sessions-and-orchestration.md)
