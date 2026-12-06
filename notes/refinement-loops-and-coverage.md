# Refinement Loops and Coverage

Domain 1.2 skill note for CCAR-F.

A single delegation round is not enough. The coordinator must evaluate coverage and re-delegate for gaps.

## Loop shape

1. Decompose the topic into broad subtopics.
2. Dispatch isolated spokes with explicit context.
3. Aggregate results at the hub.
4. Score each subtopic as well-covered, partial, or missing.
5. Re-delegate only the gaps with targeted queries and prior findings.
6. Stop when coverage meets threshold or max iterations / remaining gaps are reported.

## Coverage states

| State | Meaning | Next action |
| --- | --- | --- |
| Well covered | Enough corroborating findings from required spokes | Keep |
| Partial | Some signal, but thin or single-source | Targeted follow-up |
| Missing | No usable findings for a required subtopic | Re-delegate immediately |

## Completeness check

Before synthesis, enforce:

```text
dispatched_units == returned_units
or every missing unit is named in the report
```

Silent omission is the most dangerous failure mode. A fluent report on 10 of 12 subsidiaries is still a fail if two never returned.

## Targeted follow-up vs full rerun

| Situation | Prefer |
| --- | --- |
| One subtopic missing | Re-delegate only that subtopic |
| Many partials with shared root cause | Fix decomposition, then re-dispatch affected set |
| Conflicting facts | Keep both with sources or escalate |
| Hard failure / timeout | Retry, reroute, or report the gap |

## Renewable-energy benchmark

For `renewable energy technologies`, completeness requires all of:

| Subtopic | Required |
| --- | --- |
| solar | Yes |
| wind | Yes |
| geothermal | Yes |
| tidal | Yes |
| biomass | Yes |
| fusion | Yes |

If the report only covers solar and wind, the root cause is coordinator decomposition.

## Related notes

- [Hub-and-spoke coordinator](hub-and-spoke-coordinator.md)
- [Subagent context passing](subagent-context-passing.md)
- [Practice exercise](practice-hub-spoke-research-coordinator.md)
