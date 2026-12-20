# Contributing

- Branch from `main` as `type/short-description`. Types: `feat`, `fix`, `docs`, `test`,
  `refactor`, `chore`, `eval`. Never push to `main`.
- Commits follow Conventional Commits: `feat(calc): add 401k remaining room`.
- PRs are squash-merged. The description covers what, why and how it was verified.
  CI (`ruff`, `mypy`, `pytest`) must pass.
- Run evals only for substantial changes (switching models, rewriting a system prompt,
  redesigning tools), and put before/after results in the PR. When a feature changes what
  the agent can do, add eval questions.
- Fictional data only in tests, evals and examples. API keys only in `.env`; keep
  `.env.example` updated. Redact PII before sending documents to a model.
- Tag the end of each [roadmap](docs/roadmap.md) stage: `v0.1.0`, `v0.2.0`, ...
