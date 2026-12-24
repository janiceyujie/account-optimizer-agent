# account-optimizer-agent

An AI assistant that helps people working in the US on an H-1B visa discover which accounts and strategies are available to them and decide how much to put where, with every number computed by tested code and every rule cited from an official source.

> **Not financial, tax or legal advice.** This is a personal learning project. All results are estimates for educational purposes only. Rules and limits change every year; always check the official sources and talk to a qualified professional before making decisions.

## What it does

Ask questions in plain language, such as:

- "How much more can I put into my 401(k) this year?"
- "Should my next dollar go to the employer match, HSA, Roth IRA or mega backdoor Roth?"
- "Pre-tax or Roth 401(k) for my situation?"
- "Does my company plan allow after-tax contributions and in-plan Roth conversions?"
- "How much tax will I owe on my RSU vest if withholding is only 22%?"
- "What happens to my HSA and 401(k) if I change from F-1 to H-1B, or leave the US?"

It also surfaces options you did not ask about, such as an after-tax 401(k) you did not know your plan allows, or HSA room left this year.

Accounts and strategies in scope (not a fixed list; more are added as they become relevant):

- **Employer plans**: 401(k) pre-tax, Roth 401(k), after-tax 401(k) for mega backdoor Roth, employer match
- **IRAs**: traditional, Roth, backdoor Roth
- **Health and benefits**: HSA, health FSA, dependent care FSA, commuter benefits
- **Equity compensation**: ESPP, RSU
- **Other**: 529 plans, HYSA, taxable brokerage

## How it works

Three design rules shape the whole system:

1. **The model never does math.** All amounts come from pure Python functions with unit tests. The LLM understands the question, picks a tool, fills in the arguments and explains the result. See [ADR-0002](docs/decisions/0002-llm-does-not-calculate.md).
2. **Every rule has a year and a source.** Limits live in yearly rule files with the official URL. If no official source is found, the assistant says it is not sure instead of guessing.
3. **One core, two entry points.** The same calculators and rule retrieval serve a mobile-first web app and an MCP server that users can call from their own agent. See [ADR-0003](docs/decisions/0003-mcp-server-entry.md).

### Architecture

```mermaid
flowchart LR
    subgraph Entry["Entry points"]
        WEB["Mobile-first PWA<br/>React + Vite + TS"]
        CLI["CLI"]
        EXT["User's own agent<br/>Claude, ChatGPT, ..."]
    end

    WEB -- "Clerk JWT" --> API["FastAPI"]
    CLI --> AGENT
    API --> AGENT["Chat agent<br/>tool-use loop"]
    EXT -- "MCP" --> MCP["MCP server"]

    AGENT --> LLM["Model layer<br/>(self-written)"]
    LLM --> CLAUDE["Claude"]
    LLM --> OPENAI["OpenAI"]

    subgraph Core["Shared core"]
        CALC["Calculators<br/>pure Python functions"]
        RULES["Yearly rule data<br/>value + year + source URL"]
        RAG["Rules Q&A<br/>retrieval over official docs"]
    end

    AGENT --> CALC
    AGENT --> RAG
    MCP --> CALC
    MCP --> RAG
    CALC --> RULES

    RAG --> DB[("Postgres + pgvector<br/>Neon")]
    API --> DB
    API -- "presigned upload" --> R2[("Cloudflare R2<br/>plan PDFs, paystubs")]
    R2 --> WORKER["Background jobs<br/>parse, redact PII, embed"]
    WORKER --> DB

    EVALS["Evals<br/>per component, per model"] -.-> AGENT
    EVALS -.-> CALC
    EVALS -.-> RAG
```

### Components

| Component | Responsibility | AI skill practiced |
| --- | --- | --- |
| Chat agent | Understand the question, choose tools, answer with sources | Tool use, multi-turn conversation |
| Model layer | One interface over Claude and OpenAI; logs cost and latency | Model comparison, cost control |
| Calculators | Limits, remaining room, savings order, pre-tax vs Roth, RSU/ESPP, status changes | Tool design, structured output |
| Rule data | Yearly limits, each with tax year and official URL | |
| Rules Q&A | Answers from IRS/USCIS documents and company plan PDFs, with citations | RAG, citations, refusing when unsure |
| Data import | Manual entry first; later paystub upload with PII redaction and user confirmation | Vision, PII redaction, extraction |
| MCP server | Exposes calculators and rule retrieval as MCP tools | MCP |
| Evals | Questions and expected answers per component, run against each model and prompt | Evals |

## Tech stack

| Area | Choice |
| --- | --- |
| Backend | Python, FastAPI, Pydantic |
| Frontend | React, Vite, TypeScript, mobile-first PWA |
| Models | Claude (primary), OpenAI (comparison), via a self-written model layer |
| Agent interop | MCP server (official Python MCP SDK) |
| Database | Postgres + pgvector, hosted on Neon |
| Auth | Clerk (Google sign-in) |
| Hosting | Render (API), Vercel (frontend) |
| File storage | Cloudflare R2 |

Reasons and alternatives for each choice: [ADR-0001](docs/decisions/0001-initial-tech-choices.md).

## Repository layout

One monorepo for backend and frontend, so API changes and regenerated frontend types ship together.

```
backend/      Python: FastAPI API, chat agent, model layer (Claude + OpenAI),
              calculators, CLI, MCP server, data import, DB migrations, unit tests
frontend/     React + Vite + TypeScript mobile-first PWA (planned)
rules/        Yearly rule data as YAML (e.g. 2026.yaml), each value with tax year
              and official source URL; versioned in the repo, not in the database
evals/        Per-component questions, scoring scripts, model comparison reports
docs/         Architecture decision records and weekly journal
```

## Status

Early development. Working today: 2026 contribution limits with IRS sources, and a tested calculator for how much more you can put into a 401(k) this year (including catch-up, the Roth catch-up rule and after-tax room). It is available as a local MCP server (see below). Next: a CLI chat agent. See the [roadmap](docs/roadmap.md).

## Use it from Claude (MCP)

The calculators run as a local MCP server. With [uv](https://docs.astral.sh/uv/) installed and this repo cloned, add it to Claude Code:

```bash
claude mcp add account-optimizer -- uv --directory /path/to/account-optimizer-agent/backend run account-optimizer-mcp
```

For Claude Desktop, add the same command to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "account-optimizer": {
      "command": "uv",
      "args": ["--directory", "/path/to/account-optimizer-agent/backend", "run", "account-optimizer-mcp"]
    }
  }
}
```

Then ask, for example, "I'm 55 and have put $15,000 into my 401(k) this year. How much more can I contribute?"

## Model comparison results

_Coming soon._ Each component will be evaluated on the same question set across models (for example Claude Haiku, Sonnet and Opus, and OpenAI models), reporting:

| Model | Tool choice accuracy | Argument accuracy | Answer quality | Cost per question | Latency |
| --- | --- | --- | --- | --- | --- |
| _TBD_ | | | | | |

Eval questions use fictional example profiles only.

## Privacy

- No API keys or `.env` files in the repo; only `.env.example`.
- No real personal financial data, paystubs or plan documents in the repo. Evals and demos use fictional profiles with hand-checked answers.

## Project docs

- [Architecture decision records](docs/decisions/README.md)
- [Weekly journal template](docs/journal/template-weekly.md)
