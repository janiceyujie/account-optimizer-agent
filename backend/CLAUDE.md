# backend/CLAUDE.md

Python 3.15 project managed with uv. Run everything from `backend/`:

```bash
uv sync                      # install dependencies
uv add <package>             # runtime dependency (uv add --dev for tooling)
uv run ruff check .          # lint
uv run ruff format --check . # format check (drop --check to apply)
uv run mypy                  # strict type check
uv run pytest                # tests
uv run account-optimizer     # CLI
```

Package `src/account_optimizer/`: `agent/` (chat agent), `llm/` (model layer), `calculators/`, `mcp_server/` (not named `mcp`, to avoid shadowing the SDK), `api/` (FastAPI), `rules.py` (loads `rules/<year>.yaml`), `cli.py`. Tests in `tests/`.

A Claude Code hook runs `ruff check --fix` and `ruff format` on each Python file you edit here; remaining lint errors still need fixing.

## MCP server

`mcp_server/server.py` uses the official MCP SDK v2 (`MCPServer`, formerly FastMCP). Tools convert results with `serialization.to_jsonable` (amounts as decimal strings) and re-raise `ValueError` as `ToolError`, since other exceptions reach the client only as "Error executing tool". Test tools in-process with `mcp.Client(server)`.

## Calculators

- Input: a profile and a `RuleSet`. Output: the result, the calculation steps, the `RuleValue`s used (`rules_used`) and the estimate-only disclaimer.
- Use `Decimal` for amounts, never `float`.
- Never hardcode a rule value, even a statutory one that never changes (such as catch-up age 50); read it from the `RuleSet` and add it to `rules_used`. Only non-rule numbers (input validation bounds, unit conversions) stay in code.
