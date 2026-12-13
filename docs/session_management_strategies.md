# Session Management Strategies Documentation

The `session_management_strategies` exercise models when Claude Code `--resume` is appropriate and when file changes make a fresh session with summary injection safer. It uses an offline named-session store, a 10-file TypeScript fixture corpus, and deterministic advice reports.

Background reading: [notes/sessions-and-orchestration.md](../notes/sessions-and-orchestration.md).

## Purpose

This exercise teaches the CCAR-F session-management rule:

- resume is appropriate when the filesystem state has not diverged from the saved session context
- resume can produce stale advice when old file-read tool results remain in history after files change
- a structured summary preserves prior conclusions without carrying raw stale tool output
- a fresh session can target only changed files while staying consistent with current code

## Process Flow

```mermaid
flowchart TD
    namedSession["Named session --name"] --> initialAnalysis["Analyze 10 files"]
    initialAnalysis --> summary["Structured summary"]
    initialAnalysis --> oldTranscript["Old file-read tool results"]
    summary --> fixes["Apply 3 fixes"]
    oldTranscript --> staleResume["Resume --resume"]
    fixes --> staleResume
    summary --> freshStart["Fresh session with summary"]
    fixes --> freshStart
    freshStart --> targetedRead["Read only changed files"]
    staleResume --> comparison["Compare advice quality"]
    targetedRead --> comparison
```

## Module Map

| File | Responsibility |
| --- | --- |
| `src/session_management_strategies/models.py` | Dataclass contracts for sessions, file-read tool results, findings, summaries, advice, and comparisons. |
| `src/session_management_strategies/store.py` | In-memory named-session store simulating Claude Code `--name` and `--resume`. |
| `src/session_management_strategies/analyzer.py` | Reads the 10-file corpus, records raw file contents in the session transcript, and emits structured findings. |
| `src/session_management_strategies/summary.py` | Builds a concise summary of conclusions without raw tool output. |
| `src/session_management_strategies/fixes.py` | Applies substantive fixes to exactly `02_auth.ts`, `05_payments.ts`, and `09_reports.ts`. |
| `src/session_management_strategies/resume_path.py` | Resumes the named session and exposes stale advice from old transcript contents. |
| `src/session_management_strategies/fresh_path.py` | Starts fresh with injected summary and re-analyzes only the changed files. |
| `src/session_management_strategies/pipeline.py` | Orchestrates the full scenario in a temporary working copy. |
| `src/session_management_strategies/demo.py` | Prints named-session state, stale resume advice, fresh advice, and comparison metrics. |
| `fixtures/session_target/` | Ten TypeScript files used as the initial codebase. |
| `tests/test_session_management_strategies.py` | Focused tests for named resume, structured summaries, stale contradictions, targeted re-analysis, and verdict. |

## Scenario

The named session is `ten-file-codebase-audit`. It initially reads all 10 TypeScript files and records one finding per file. The summary keeps only file names, issues, severities, and recommendations.

After the summary is created, the exercise fixes three files:

| File | Initial issue | Fix |
| --- | --- | --- |
| `02_auth.ts` | Assignment-in-condition promotes users accidentally. | Use strict equality. |
| `05_payments.ts` | Negative payment amount is accepted. | Reject amounts less than or equal to zero. |
| `09_reports.ts` | Average calculation divides by zero on empty input. | Return zero before division when input is empty. |

## Resume vs Fresh Start

| Strategy | Context source | Files inspected after fixes | Result |
| --- | --- | --- | --- |
| Resume | Old transcript plus current files | Old transcript still contains all 10 file reads | Produces stale recommendations for already-fixed issues. |
| Fresh with summary injection | Structured summary plus current reads | Only the 3 changed files | Preserves prior knowledge and gives consistent current advice. |

The important distinction is not memory versus no memory. The fresh path still preserves prior conclusions through the summary, but it does not carry old raw file contents as authoritative tool results.

## Run Commands

From the repository root:

```bash
PYTHONPATH=src ../.venv/bin/python -m session_management_strategies.demo
```

Run focused tests:

```bash
../.venv/bin/python -m pytest tests/test_session_management_strategies.py
```

## Failure Diagnostics

| Symptom | Likely root cause | Fix |
| --- | --- | --- |
| Resume gives advice about code that no longer exists | Old file-read tool results are still in session history. | Start fresh and inject a structured summary. |
| Fresh session loses all prior context | The summary is too thin or missing. | Include file names, issues, severities, and recommendations. |
| Fresh session re-reads all files | Changed-file set is not specified. | Target only files changed since the prior analysis. |
| Summary prompt contains raw code | Summary copied tool output instead of conclusions. | Store concise findings only. |
| Test fixtures mutate after demo | Fixes are applied to tracked files directly. | Run the scenario in a temporary working copy. |
