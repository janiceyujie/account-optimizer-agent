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

1. **The model never does math.** Every amount is computed by a pure Python function in the `backend/` calculators package and covered by unit tests. The LLM only interprets the question, selects tools, fills in arguments and explains results. Never write prompts or code that ask a model to compute numbers. ([ADR-0002](docs/decisions/0002-llm-does-not-calculate.md))
2. **Every rule has a year and a source.** Each limit or rule value records its tax year and an official URL (IRS, SSA, USCIS). Tool responses include the source, the year and an "estimate only" note, because MCP clients may show them without our own agent in between. ([ADR-0003](docs/decisions/0003-mcp-server-entry.md))
   Never hardcode a rule value in code, even one set by statute that never changes (such as the catch-up age 50): put it in `rules/<year>.yaml` with its source, read it from the `RuleSet`, and list it in `rules_used`. Only non-rule numbers (validation bounds, unit conversions) stay in code. ([ADR-0004](docs/decisions/0004-rule-values-live-in-yearly-files.md))
3. **Say "not sure" without a source.** If retrieval finds no official source, answer that it is uncertain instead of guessing.
4. **Calculators are pure functions.** Input: a profile and rule values. Output: a result, the calculation steps and the rule values used. No network, no model calls, no database access.
5. **The agent talks only to our model layer**, never to a provider SDK directly, so models can be swapped and compared with the same evals.

## Repository layout

One monorepo ([ADR-0001](docs/decisions/0001-initial-tech-choices.md)). Planned top-level folders:

```
backend/      Python: FastAPI API, chat agent, model layer (Claude + OpenAI),
              calculators, CLI, MCP server, data import, DB migrations, unit tests
frontend/     React + Vite + TypeScript mobile-first PWA (from Stage 2)
rules/        Yearly rule data as YAML (e.g. 2026.yaml), each value with tax year
              and official source URL; versioned in the repo, not in the database
evals/        Per-component questions, scoring scripts, model comparison reports
docs/         Architecture decision records and weekly journal
```

Inside `backend/`, calculators are pure functions in their own package, and the agent calls providers only through the model layer. Directories are created as each stage needs them.

## Commands

The backend is a Python 3.15 project managed with [uv](https://docs.astral.sh/uv/), in `backend/`. Run everything from `backend/`:

```bash
uv sync                      # install dependencies into backend/.venv
uv add <package>             # add a runtime dependency (uv add --dev for tooling)
uv run ruff check .          # lint
uv run ruff format --check . # format check (drop --check to apply)
uv run mypy                  # type check (strict, configured in pyproject.toml)
uv run pytest                # tests
uv run account-optimizer     # CLI entry point
```

CI (`.github/workflows/ci.yml`) runs the four checks on every pull request.

Package layout under `backend/src/account_optimizer/`: `agent/` (chat agent), `llm/` (model layer), `calculators/` (pure functions), `mcp_server/` (MCP server; not named `mcp` to avoid shadowing the SDK), `api/` (FastAPI), `cli.py`. Tests live in `backend/tests/`.

A Claude Code hook in `.claude/settings.json` runs `ruff check --fix` and `ruff format` on each Python file under `backend/` after Claude edits it. It never blocks an edit; remaining lint errors still need fixing.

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
