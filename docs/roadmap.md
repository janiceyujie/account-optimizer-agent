# Roadmap

Each stage ships with its own evals and ends with a tag (`v0.1.0` for Stage 1, and so on).

| Stage | Feature | Status |
| --- | --- | --- |
| 1 | Contribution limits calculator via CLI, with Claude tool use; local MCP server | In progress |
| 2 | Savings order (match, HSA, Roth IRA, mega backdoor) and pre-tax vs Roth; mobile web UI | Planned |
| 3 | Rules Q&A with official sources, plus RAG over your company's 401(k) plan PDF | Planned |
| 4 | RSU and ESPP tax estimates (under-withholding at vest, year-end amount owed) | Planned |
| 5 | Impact of visa status changes (F-1 to H-1B, green card, leaving the US) on each account | Planned |
| 6 | Paystub parsing to fill in year-to-date contributions, with PII redaction | Planned |

## Stage 1

- [x] 2026 rule data with IRS sources (`rules/2026.yaml`)
- [x] 401(k) remaining room calculator
- [x] Local MCP server
- [ ] Model layer (Claude and OpenAI)
- [ ] CLI agent with tool use
- [ ] Evals: tool choice and argument accuracy, model comparison
