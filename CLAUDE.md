# CLAUDE.md

`account-optimizer-agent` helps people working in the US on an H-1B visa discover which accounts and strategies are available to them and how much to put where. It is a personal learning project for AI engineering. Results are estimates only, never financial advice.

When adding features, prefer surfacing applicable options the user has not asked about over answering only the narrow question. Accounts in scope are in [README.md](README.md), the plan in [docs/roadmap.md](docs/roadmap.md); reasoning behind major choices is in [docs/decisions/](docs/decisions/README.md).

## Non-negotiable principles

1. **The model never does math.** Every amount comes from a tested pure Python function; the LLM only interprets, selects tools, fills arguments and explains. ([ADR-0002](docs/decisions/0002-llm-does-not-calculate.md))
2. **Every rule has a year and a source.** Rule values live in `rules/<year>.yaml` with an official URL (IRS, SSA, USCIS). Tool responses include the source, the year and an "estimate only" note. ([ADR-0003](docs/decisions/0003-mcp-server-entry.md))
3. **Say "not sure" without a source.** Never guess a rule value.
4. **Calculators are pure functions.** No network, model calls or database access.
5. **The agent talks only to our model layer**, never to a provider SDK directly.

## Layout

`backend/` Python (API, agent, model layer, calculators, CLI, MCP server, tests) · `frontend/` React PWA (Stage 2) · `rules/` yearly rule YAML · `evals/` eval sets and reports · `docs/` ADRs and journal. Each folder may have its own `CLAUDE.md` with details.

## Workflow

@CONTRIBUTING.md
