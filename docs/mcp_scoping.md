# MCP Scoping Documentation

The `mcp_scoping` exercise teaches Claude Code MCP server placement, secret-safe environment variable expansion, MCP resources as content catalogues, and enhanced tool descriptions that compete with built-in tools.

## Purpose

This exercise proves the CCAR-F scoping hierarchy:

- team-wide servers belong in project `.mcp.json` (version-controlled)
- personal or experimental servers belong in `~/.claude.json` (not shared)
- credentials use `${GITHUB_TOKEN}` expansion instead of committed secrets
- resources expose readable catalogues so agents skip exploratory fan-out
- rich MCP tool descriptions are required to outcompete sparse built-ins like Grep

## Process Flow

```mermaid
flowchart TD
    projectCfg[".mcp.json team scope"] --> githubRemote["github http remote"]
    githubRemote --> tokenExpand["Bearer dollar-brace GITHUB_TOKEN"]
    userCfg["~/.claude.json user scope"] --> experimental["experimental-notes stdio"]
    offlinePkg["src/mcp_scoping"] --> resource["db://schema/main"]
    offlinePkg --> richTools["Enhanced MCP descriptions"]
    richTools --> preferMcp["Prefer search_codebase over Grep"]
```

## Module Map

| File | Responsibility |
| --- | --- |
| `src/mcp_scoping/models.py` | Config, resource, tool, validation, and selection models. |
| `src/mcp_scoping/project_config.py` | Load and validate committed `.mcp.json` without raw secrets. |
| `src/mcp_scoping/user_config.py` | Merge `experimental-notes` into `~/.claude.json`. |
| `src/mcp_scoping/resources.py` | Schema catalogue resource at `db://schema/main`. |
| `src/mcp_scoping/tools.py` | Enhanced MCP tools plus a sparse Grep-like built-in for contrast. |
| `src/mcp_scoping/selection.py` | Offline heuristic that prefers rich MCP descriptions. |
| `src/mcp_scoping/demo.py` | Prints scoping table, validation, resource payload, and selection. |

## Scoping Hierarchy

| Scope | File | Shared | Use for |
| --- | --- | --- | --- |
| Project | `.mcp.json` | Yes | Official team integrations such as GitHub |
| User | `~/.claude.json` | No | Personal or experimental servers |

Anti-pattern: putting team servers only in `~/.claude.json`, or inventing a custom server when an official community remote already exists.

## Environment Variable Expansion

Project `.mcp.json` authenticates the GitHub remote with:

```json
"Authorization": "Bearer ${GITHUB_TOKEN}"
```

Each developer sets `GITHUB_TOKEN` locally. The committed file must never contain a real PAT.

## MCP Resource Catalogue

| Field | Value |
| --- | --- |
| `uri` | `db://schema/main` |
| `name` | Main database schema |
| `mimeType` | `application/json` |
| `description` | Catalogue of tables and column types for agent visibility without exploratory list/describe calls |

Payload includes `customers`, `orders`, and `refunds` with column types so agents can skip `list_tables` / `describe_table` loops.

## Enhanced Tool Descriptions

MCP tools such as `search_codebase` and `query_schema` use 3–5 sentence descriptions covering:

- what the tool does
- what it returns
- when to use it
- how it compares to built-ins (explicit Grep contrast for semantic search)

Sparse descriptions lose selection priority to built-ins.

## Run Commands

From the repository root:

```bash
PYTHONPATH=src ../.venv/bin/python -m mcp_scoping.demo
```

Run focused tests:

```bash
../.venv/bin/python -m pytest tests/test_mcp_scoping.py
```

Confirm no secrets are staged:

```bash
git diff -- .mcp.json
```

## Failure Diagnostics

| Symptom | Likely root cause | Fix |
| --- | --- | --- |
| Teammates missing GitHub MCP | Server only in `~/.claude.json` | Move official servers to project `.mcp.json` |
| Token appears in git history | PAT written into `.mcp.json` | Use `${GITHUB_TOKEN}` and rotate the leaked token |
| Agent keeps calling Grep for semantic tasks | MCP description is one sparse sentence | Expand to 3–5 sentences with Grep contrast |
| Agent lists every table before querying | No schema resource | Publish `db://schema/main` with table/column catalogue |
| Personal experiment leaks into the repo | `~/.claude.json` copied into project | Keep user config outside version control |
