# Sessions and Orchestration

Last updated: 2026-12-06

Sections: session lifecycle, fork vs resume, SessionStore, and orchestration pattern tradeoffs.

Cross-host durable sessions and multi-agent orchestration are both CCAR-F Domain 1 / Domain 5 topics. Catch these anti-patterns early:

- assuming subagents inherit parent memory
- treating arbitrary iteration caps as the primary stop condition
- forking when you only needed resume
- letting spokes talk to each other outside the hub

## Session rules

1. Capture the session ID when you need multi-user resume or non-latest return.
2. Use continue for one-conversation-per-directory apps.
3. Use resume when you already know the session ID.
4. Use fork when you need divergent exploration from a shared baseline.
5. Remember that fork copies conversation history, not filesystem checkpoints.

## Orchestration comparison

| Pattern | Context model | Returns | Talks to | Cost profile | Best for |
| --- | --- | --- | --- | --- | --- |
| Single agent | One shared conversation | Final answer | Caller | Lowest | Tightly coupled coding or sequential diagnosis |
| Subagent (`Task`/`Agent`) | Fresh isolated window | Final summary only | Caller / coordinator | Separate prompt cache | Parallel research slices |
| Hub-and-spoke coordinator | Parent holds plan; workers get packed prompts | Merged result after reduce | Orchestrator as final reduce step | Higher token spend | Broad independent subtopics |
| Peer/team messaging | Named agents exchange updates | Messages, task updates, final answer | Any named peer plus lead | Highest coordination overhead | Debate or contested decisions |

Work starts with the cheapest pattern that can cover the question. Merging, not chatting between spokes, is the default reduce step.

## Resume vs continue vs fork

| Operation | What it does | Original session | Use when |
| --- | --- | --- | --- |
| Continue | Picks newest session in the working directory | Unchanged and extended | Single active conversation |
| Resume | Loads a specific session ID | Unchanged and extended | Multi-user apps or returning to an older thread |
| Fork | Copies history into a new session ID | Preserved | A/B exploration from a shared analysis baseline |

Self-contained forks are ideal when two approaches should diverge after the same research briefing. Highest risk: editing the same files from two forks without checkpointing.

### Fork decision checklist

| Question | Fork | Resume / continue |
| --- | --- | --- |
| Do I need the original thread intact? | Yes | No |
| Am I exploring mutually exclusive strategies? | Yes | No |
| Do I only need to keep chatting in the same thread? | No | Yes |
| Do I need filesystem rewind too? | Not enough by itself; add checkpoints | Same |

## SessionStore essentials

| Method | Required | Purpose |
| --- | --- | --- |
| `append` | Yes | Mirror transcript batches to external storage |
| `load` | Yes | Restore a session for resume/continue |
| `listSessions` / `listSessionSummaries` | No | Discover sessions across hosts |
| `delete` | No | Cascade delete main + subkeys |
| `listSubkeys` | No | Restore subagent transcripts on resume |

Rules:

1. Use SessionStore when hosts do not share a local filesystem.
2. Resume from a matching working directory / project key.
3. Implement `listSubkeys` if subagent transcripts must come back with the parent.
4. Treat `subpath` values such as `subagents/agent-...` as opaque suffixes.

## Choosing an orchestration style

| Signal | Prefer |
| --- | --- |
| One tightly ordered coding task | Single agent |
| Broad research with independent facets | Hub-and-spoke subagents |
| Need A/B strategy after shared analysis | `fork_session` + independent resumes |
| Need durable multi-host continuity | SessionStore-backed resume |
| Need contested multi-perspective debate | Explicit peer messaging only if hub-and-spoke is insufficient |

### Anti-patterns

- put `Task`/`Agent` on a subagent and allow recursive uncontrolled spawning
- rely on `/subtask` style informal handoffs without explicit context
- use peer `SendMessage` as a substitute for coordinator aggregation
- assume Anthropic SessionStore behavior without implementing the adapter methods you need

## Quick drills

1. Draw the path for: analyze auth once, then explore OAuth and JWT in parallel without losing the original thread.
2. Map which SessionStore methods you need for serverless resume with subagent history.
3. Rewrite a peer-to-peer research design into hub-and-spoke with a coverage check.

## Related notes

- [Hub-and-spoke coordinator](hub-and-spoke-coordinator.md)
- [Subagent context passing](subagent-context-passing.md)
- [Refinement loops and coverage](refinement-loops-and-coverage.md)
