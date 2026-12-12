# backend

Python backend for account-optimizer-agent, managed with [uv](https://docs.astral.sh/uv/).

```
src/account_optimizer/
  agent/         Chat agent (tool-use loop); calls models only through llm/
  llm/           Model layer over Claude and OpenAI
  calculators/   Pure functions that compute every amount, with unit tests
  mcp_server/    MCP server exposing calculators and rule retrieval
  api/           FastAPI app (from Stage 2)
  cli.py         Command-line entry point
tests/           pytest tests
```

## Setup

```bash
cd backend
uv sync                 # create .venv and install dependencies
cp ../.env.example ../.env   # then fill in your own API keys
```

## Checks (same as CI)

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest
```

Run the CLI with `uv run account-optimizer`.
