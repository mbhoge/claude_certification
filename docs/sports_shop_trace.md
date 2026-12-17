# Sports Shop Trace Documentation

The `sports_shop_trace` exercise is a Claude Code built-in tools lab. It ships a literal `sports-shop/` project with Bash denied, a PreToolUse tool logger, and a deprecated `processLegacyOrder` refactor path that requires Grep, Glob, and Edit in the correct order.

## Purpose

This exercise teaches:

- PreToolUse hooks record every tool call before execution
- denying Bash restores Grep and Glob on macOS, Linux, and WSL
- Grep finds function callers; Glob finds test file paths
- barrel re-exports hide callers from a naive Grep
- Edit is the default change tool; uniqueness failures need longer context (exam fallback: Read + Write)

## Process Flow

```mermaid
flowchart TD
    prompt["Lesson prompts"] --> settings["Deny Bash"]
    settings --> tools["Grep Glob Read Edit"]
    tools --> hook["PreToolUse log-tool.mjs"]
    hook --> log["tool-log.txt"]
    prompt --> grepCallers["Grep processLegacyOrder"]
    grepCallers --> globTests["Glob test files"]
    grepCallers --> barrel["Read utils/index.ts"]
    barrel --> alias["Grep submitLegacyOrder"]
    alias --> checkout["Checkout.ts"]
    prompt --> editOP["Edit OrderProcessor.ts"]
    prompt --> editRH["Edit handleRefund only"]
```

## Module Map

| Path | Responsibility |
| --- | --- |
| `sports-shop/` | Eleven-file Claude Code practice project. |
| `sports-shop/.claude/settings.json` | Denies Bash; registers PreToolUse logger. |
| `sports-shop/.claude/hooks/log-tool.mjs` | Appends `tool_name` + `tool_input` to sibling `tool-log.txt`. |
| `src/sports_shop_trace/fixture.py` | Validates the 11-file layout and content contracts. |
| `src/sports_shop_trace/tools_sim.py` | Offline Grep/Glob/Read/Edit/Write with tool logging. |
| `src/sports_shop_trace/workflow.py` | Five-step exam-correct tool sequence. |
| `src/sports_shop_trace/demo.py` | Prints fixture validation, steps, and tool log. |

## Why Bash Is Denied

On macOS, Linux, and WSL, Claude Code may leave Grep and Glob out of the default tool set and search through Bash instead. Denying Bash in project settings brings Grep and Glob back for this practice question.

## Tool Choice Rules

| Job | Correct tool | Why |
| --- | --- | --- |
| Find callers of `processLegacyOrder` | Grep | Call sites are text inside files. |
| Find tests for those callers | Glob | Test names mirror source paths; tests lack the deprecated name. |
| Discover aliased usage | Read barrel, then Grep `submitLegacyOrder` | `Checkout.ts` never contains `processLegacyOrder`. |
| Change one call site | Edit | Sends only old/new strings; cheaper than Read + Write. |
| Edit uniqueness failure | Longer `old_string`, or exam answer Read + Write | Short strings that match multiple times do not apply. |

## Interactive Claude Code Prompts

From `sports-shop/`:

```bash
cd sports-shop
claude
```

Trust the folder if asked. Then:

1. Find every file that calls `processLegacyOrder`.
2. Find the test files for those callers.
3. Does any file use `processLegacyOrder` under another name?
4. In `src/OrderProcessor.ts`, replace `processLegacyOrder(orderId)` with `processOrder(orderId, { validate: true })`, and fix the import.
5. In `src/RefundHandler.ts`, replace `processLegacyOrder(orderId)` with `processOrder(orderId, { validate: true })` in `handleRefund` only.

Inspect `../tool-log.txt` after each step. The log stays empty until the first tool call.

## Run Commands

Offline demo and tests:

```bash
PYTHONPATH=src ../.venv/bin/python -m sports_shop_trace.demo
../.venv/bin/python -m pytest tests/test_sports_shop_trace.py
```

## Failure Diagnostics

| Symptom | Likely root cause | Fix |
| --- | --- | --- |
| Claude uses Bash to search | Bash not denied | Deny Bash in `.claude/settings.json` |
| Callers found with Glob | Wrong tool for file contents | Use Grep for function names |
| Tests not found with Grep | Tests never mention the deprecated symbol | Use Glob on `*.test.*` paths |
| Checkout missed | Only searched the original name | Read the barrel and Grep `submitLegacyOrder` |
| RefundHandler unchanged | Short Edit matched three times | Use longer context, or exam fallback Read + Write |
| Tool log empty | Hook not registered or Claude has not called a tool yet | Confirm PreToolUse command hook; make a tool call |
