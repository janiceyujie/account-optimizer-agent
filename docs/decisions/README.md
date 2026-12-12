# Architecture Decision Records (ADRs)

Only decisions that are worth telling as a story get their own ADR; general tech choices are all recorded in 0001. For a new decision, copy [0000-template.md](0000-template.md) and use the next number. When a decision is reversed, do not delete the old file: set its status to "Superseded" and link to the new ADR.

| # | Decision | Date |
| --- | --- | --- |
| [0001](0001-initial-tech-choices.md) | Initial tech choices (backend, frontend, models, database, auth, hosting, storage) | 2026-12-12 |
| [0002](0002-llm-does-not-calculate.md) | Code does all the math; the model never calculates | 2026-12-11 |
| [0003](0003-mcp-server-entry.md) | An MCP server as a second entry point alongside the web app | 2026-12-12 |
