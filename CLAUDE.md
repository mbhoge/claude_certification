# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A study repository for the **Claude Certified Architect – Foundations** exam (CCAR-F). It is not a shipping
application — it's a set of self-contained Python exercises (`src/<exercise>/`), matching tests
(`tests/test_<exercise>.py`), and docs (`docs/<exercise>.md`) that each drill one CCAR-F exam pattern (agentic
loops, hub-and-spoke coordination, MCP scoping, structured tool errors, session management, etc.), plus a small
TypeScript fixture project (`sports-shop/`) used for a Claude Code tool-use trace exercise.

## Commands

Python exercises run against a local venv one level up from this repo (`../.venv`):

```bash
# Run all tests for one exercise
../.venv/bin/python -m pytest tests/test_<exercise>.py

# Run a single test
../.venv/bin/python -m pytest tests/test_<exercise>.py::test_name

# Run an exercise's demo/CLI (PYTHONPATH must point at src/)
PYTHONPATH=src ../.venv/bin/python -m <exercise>.demo
PYTHONPATH=src ../.venv/bin/python -m research_coordinator.cli --topic "renewable energy technologies" --offline
```

`tests/conftest.py` also inserts `src/` onto `sys.path`, so pytest invocations don't need `PYTHONPATH` set
manually — only direct `python -m` demo/CLI runs do.

Exercise name → module mapping is 1:1 (e.g. `src/agent_sdk_hooks/` ↔ `tests/test_agent_sdk_hooks.py` ↔
`docs/agent_sdk_hooks.md`). See the README's exercise table for the full list and what each one benchmarks.

## Repository structure

- `notes/` — exam domain study notes (orchestration, hub-and-spoke, subagent context passing, refinement loops).
  Narrative/reference material, not code.
- `src/<exercise>/` — each exercise is an independent Python package exercising one architectural pattern. Common
  internal shape: `models.py` (dataclasses/types), the core logic module, a `demo.py` entry point, and sometimes
  `tools.py`/`hooks.py`/`agent.py` for Agent-SDK-style constructs. Packages do not import across exercises.
- `tests/` — one test file per exercise, all run via pytest with `src/` on the path.
- `docs/` — process-flow write-ups per exercise: what pattern it demonstrates and the observable success signal.
- `sports-shop/` and `.sports-shop-work/` — a small TypeScript fixture (`RefundHandler.ts`, `OrderProcessor.ts`,
  `legacyOrders.ts`, `Checkout.ts`) used as the target repo for the `sports_shop_trace` exercise, which practices
  Claude Code tool use (Grep/Glob/Edit) with Bash denied and PreToolUse logging. `.sports-shop-work/` is gitignored
  working state, not source.
- `claude_certification/` — a gitignored nested checkout; not part of this repo's tracked content.
- `fixtures/` — supporting fixture data (`review_target`, `session_target`) used by the multi-pass-review and
  session-management exercises.
- `.mcp.json` — project-scoped MCP server config (GitHub MCP server, token via `${GITHUB_TOKEN}` expansion) — itself
  the subject of the `mcp_scoping` exercise (project `.mcp.json` vs. user `~/.claude.json` scope).

## Working on an exercise

Each exercise is meant to be read as a unit: its `src/<exercise>/` package, `tests/test_<exercise>.py`, and
`docs/<exercise>.md` together define the intended behavior and the "success signal" the exercise is graded against
(stated in the README's "Exercise process-flow focus" table). When modifying an exercise, keep those three in sync —
tests encode the specific pattern being drilled (e.g. `max_iterations` coverage loops, retryability metadata on
structured tool errors, forced `tool_choice` for spoke agents), so changing the core logic without updating the
corresponding test usually indicates the exercise's pattern was broken, not improved.

Exercise packages are intentionally isolated from one another (no cross-imports) since each targets a different
exam domain in isolation — don't introduce shared abstractions across `src/<exercise>/` packages.
