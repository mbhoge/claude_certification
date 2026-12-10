# Multi-Pass Code Review Documentation

The `multi_pass_code_review` exercise models a review pipeline that avoids attention dilution by decomposing a large review into local per-file passes plus a cross-file integration pass. It compares that architecture against a deterministic single-pass baseline over a 12-file TypeScript fixture corpus.

## Purpose

This exercise teaches the CCAR-F context-management pattern:

- large one-shot reviews dilute attention across later files
- per-file passes keep local analysis depth consistent
- a separate integration pass is still required for cross-file issues
- comparison metrics make attention dilution visible instead of anecdotal

## Process Flow

```mermaid
flowchart TD
    directory["Directory path"] --> loader["load_source_files"]
    loader --> singlePass["SinglePassReviewer"]
    loader --> perFile["PerFileLocalReviewer"]
    perFile --> integration["CrossFileIntegrationPass"]
    singlePass --> comparison["ComparisonReport"]
    integration --> comparison
```

## Module Map

| File | Responsibility |
| --- | --- |
| `src/multi_pass_code_review/models.py` | Dataclass contracts for source files, findings, per-file reviews, cross-file issues, and comparison reports. |
| `src/multi_pass_code_review/loader.py` | Loads `.ts` and `.js` files and rejects directories with fewer than 10 source files. |
| `src/multi_pass_code_review/single_pass.py` | Simulates one-shot attention dilution: detailed early files, compressed middle files, superficial late files. |
| `src/multi_pass_code_review/per_file.py` | Runs consistent local analysis for each file and returns structured bug counts, severities, and line references. |
| `src/multi_pass_code_review/integration.py` | Checks cross-file data flow, API consistency, and repeated pattern usage. |
| `src/multi_pass_code_review/pipeline.py` | Orchestrates all passes and builds comparison metrics. |
| `src/multi_pass_code_review/demo.py` | Runnable demo that prints the comparison table and artefacts. |
| `fixtures/review_target/` | Twelve TypeScript files with intentional local and cross-file review signals. |
| `tests/test_multi_pass_code_review.py` | Focused tests for the file threshold, dilution symptoms, consistent depth, integration findings, and comparison output. |

## Review Passes

| Pass | Input | Output | Exam lesson |
| --- | --- | --- | --- |
| Single pass | All source files at once | Degrading file reviews and contradictory pattern treatment | Prompting harder does not fix diluted attention. |
| Per-file local pass | One source file at a time | Stable `FileReview` objects with line-specific findings | Decomposition gives each file the model's full attention. |
| Cross-file integration pass | Per-file summaries plus all source content | API, data-flow, and pattern-consistency issues | Batching alone misses concerns that span modules. |
| Comparison | Both review paths | Totals, depth scores, and dilution artefacts | The structural fix can be measured. |

## Expected Artefacts

The fixture corpus repeats a `forEach` accumulator pattern in early and late files. The single-pass reviewer flags it in early files and ignores it in `11_reporting.ts`, recording a contradictory pattern evaluation. The per-file reviewer treats the pattern consistently because each file receives the same analysis depth.

The integration pass also finds issues that local review cannot fully explain:

- `04_payments.ts` returns `ok`, while `07_invoice.ts` checks `payment.success`
- `05_inventory.ts` can over-reserve stock while `08_catalog.ts` assumes SKUs always exist
- the same accumulator pattern appears across multiple modules

## Run Commands

From the repository root:

```bash
PYTHONPATH=src ../.venv/bin/python -m multi_pass_code_review.demo
```

Run focused tests:

```bash
../.venv/bin/python -m pytest tests/test_multi_pass_code_review.py
```

## Failure Diagnostics

| Symptom | Likely root cause | Fix |
| --- | --- | --- |
| Review accepts a small directory | Loader is not enforcing the 10-file threshold. | Reject fewer than 10 `.ts` or `.js` files before review. |
| Last file has less multi-pass detail | Per-file pass is sharing a batch context. | Review each file independently and use the same structured output. |
| Cross-module contract mismatch is absent | Integration pass is missing or only reading local findings. | Feed per-file summaries plus source contents into a separate cross-file pass. |
| Comparison shows only totals | Metrics do not expose depth by file. | Include per-file issue counts and depth scores. |
| Contradictory pattern treatment is not recorded | Single-pass ignored findings are discarded. | Track patterns flagged in one file and ignored in another. |
