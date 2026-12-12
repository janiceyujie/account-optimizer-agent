# CLAUDE.md

Guidance for Claude Code when working in this repository.

## Project overview

`account-optimizer-agent` is an AI assistant that helps people working in the US on an H-1B visa find out which accounts and strategies are available to them and how much to put where. It is a personal learning project for AI engineering (tool use, RAG, evals, model comparison, MCP). Results are estimates only, never financial advice.

It is not limited to a fixed list of accounts. The goal is to help users discover every option available to them, including ones they may not know about, such as:

- Employer plans: 401(k) pre-tax, Roth 401(k), after-tax 401(k) (mega backdoor Roth, in-plan conversion), employer match
- IRAs: traditional, Roth, backdoor Roth
- Health and benefits: HSA, health FSA, dependent care FSA, commuter benefits
- Equity compensation: ESPP, RSU
- Other: 529 plans, HYSA, taxable brokerage accounts

When adding features, prefer surfacing applicable options the user has not asked about over answering only the narrow question.

See [README.md](README.md) for the architecture and roadmap, and [docs/decisions/](docs/decisions/README.md) for the reasoning behind major choices.

## Non-negotiable principles

1. **The model never does math.** Every amount is computed by a pure Python function in `calculators/` and covered by unit tests. The LLM only interprets the question, selects tools, fills in arguments and explains results. Never write prompts or code that ask a model to compute numbers. ([ADR-0002](docs/decisions/0002-llm-does-not-calculate.md))
2. **Every rule has a year and a source.** Each limit or rule value records its tax year and an official URL (IRS, SSA, USCIS). Tool responses include the source, the year and an "estimate only" note, because MCP clients may show them without our own agent in between. ([ADR-0003](docs/decisions/0003-mcp-server-entry.md))
3. **Say "not sure" without a source.** If retrieval finds no official source, answer that it is uncertain instead of guessing.
4. **Calculators are pure functions.** Input: a profile and rule values. Output: a result, the calculation steps and the rule values used. No network, no model calls, no database access.
5. **The agent talks only to our model layer** (`llm/`), never to a provider SDK directly, so models can be swapped and compared with the same evals.

## Planned layout

```
api/          FastAPI: routes, auth (Clerk JWT), user data
web/          React + Vite + TypeScript mobile-first PWA
agent/        Chat agent, tool definitions, system prompts
llm/          Model layer: one interface over Claude and OpenAI; logs cost and latency
mcp_server/   MCP server exposing calculators and rule retrieval
calculators/  Pure Python calculators, one file per calculation
rules/        Yearly rule data (e.g. 2026.yaml) with source URLs
knowledge/    Stage 3+: official documents, chunking, pgvector ingestion
ingest/       Stage 6+: paystub parsing and PII redaction
db/           Schema and migrations (Postgres + pgvector)
evals/        Per-component questions, scoring scripts, model comparison reports
tests/        Unit tests
```

Directories are created as each stage needs them.

## Commands

No code exists yet. Update this section when the project is scaffolded. Expected checks, which CI also runs:

```bash
ruff check .
ruff format --check .
mypy .
pytest
```

## Workflow rules

- Never commit to `main`. Branch as `type/short-description` (`feat`, `fix`, `docs`, `test`, `refactor`, `chore`, `eval`).
- Commit messages follow Conventional Commits: `feat(calc): add 401k remaining room`.
- PRs are squash-merged. The description covers what, why and how it was verified.
- `ruff`, `mypy` and `pytest` must pass.
- Run evals selectively, when a change is substantial: switching models, rewriting a system prompt, or redesigning tool definitions. Small tweaks (wording, a typo, a minor parameter) do not need an eval run. When evals are run, include the before and after results in the PR.
- When a new feature changes what the agent can do, add eval questions for it.
- Tag the end of each roadmap stage (`v0.1.0`, `v0.2.0`, ...).

## Data and secrets

- API keys only in `.env` (gitignored); keep `.env.example` up to date with placeholders.
- Use fictional profiles only in tests, evals, fixtures and examples. Never commit real paystubs, statements, plan PDFs or personal financial numbers, and never paste them into prompts that get logged to the repo.
- Redact PII (name, address, SSN, account numbers) from uploaded documents before sending them to a model.
