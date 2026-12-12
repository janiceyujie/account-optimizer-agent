# Contributing

This is a personal learning project, but it follows the same workflow as a team project so the history stays readable.

## Branches

Never push directly to `main`. Create a branch named `type/short-description`:

| Type | Use for |
| --- | --- |
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation only |
| `test` | Tests only |
| `refactor` | Code change with no behavior change |
| `chore` | Tooling, dependencies, config |
| `eval` | Eval questions, scoring scripts, model comparison runs |

Example: `feat/401k-remaining-room`.

## Commits

Use [Conventional Commits](https://www.conventionalcommits.org/): `type(scope): summary`.

```
feat(calc): add 401k remaining room
fix(rules): correct 2026 HSA family limit source URL
eval(agent): add argument accuracy check for tool calls
```

## Pull requests

- Every change goes through a PR and is merged with **squash merge**.
- The PR description covers:
  - **What** changed
  - **Why** it changed
  - **How it was verified** (tests, eval run, manual check)
- CI must pass before merging: `ruff`, `mypy` and `pytest`.
- Run evals selectively, when a change is substantial: switching models, rewriting a system prompt, or redesigning tool definitions. Small tweaks (wording, a typo, a minor parameter) do not need an eval run. When evals are run, include the before and after results in the PR.

## Core principle: the model never does math

All numbers come from pure Python functions in the `backend/` calculators package with unit tests. The LLM only understands the question, picks a tool, fills in arguments and explains the result. Do not add prompts that ask a model to calculate amounts. See [ADR-0002](docs/decisions/0002-llm-does-not-calculate.md).

Every rule value (limit, threshold, rate) records its tax year and an official source URL.

## Secrets and personal data

- API keys live only in `.env`, which is gitignored. Commit `.env.example` with placeholder values.
- Use **fictional data only** in tests, evals, fixtures and examples. Never commit real paystubs, statements, plan documents or personal financial numbers.
- GitHub secret scanning and push protection are enabled.

## Releases

Tag the end of each roadmap stage: `v0.1.0` for Stage 1, `v0.2.0` for Stage 2, and so on.

## Decisions

Significant decisions are recorded as ADRs in [`docs/decisions/`](docs/decisions/README.md). Copy the template and use the next number.
