# ADR-0003: An MCP server as a second entry point alongside the web app

- Status: Accepted
- Date: 2026-12-12
- Stage: Local version in Stage 1; remote version in Phase 2

## Context
More and more people ask their own AI agent to get things done instead of opening a specific website.

## Options considered
1. Only a web app with its own chat agent
2. Only an MCP server
3. Make the calculators and rule retrieval a shared core, and build both entry points: the web app and an MCP server

## Decision
Option 3. Use the official Python MCP SDK to expose the core as MCP tools. Start with a local server for Claude Desktop or Claude Code, then build a remote version with authentication.

## Rationale
The core is already pure functions plus sources, so wrapping it in MCP is a thin layer. In Stage 1 I can already ask in plain language "how much more can I contribute this year?", which is a quick win. Users bring their own agent, so I do not pay for their model usage. MCP is also an important AI engineering skill right now.

## Trade-offs and risks
I cannot control how an external agent phrases its answer, so the source, the tax year and an "estimate only" note must be part of every tool response. I am keeping my own chat agent, because that is where I practice the tool-use loop and run model comparison evals.

## When to revisit
When the MCP spec or how major agents support it changes significantly.

## The 30-second version
"One set of tools, two entry points: my own web app, and an MCP server that users can call directly from their own Claude or ChatGPT."
