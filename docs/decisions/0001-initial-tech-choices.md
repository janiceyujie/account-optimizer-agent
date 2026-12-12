# ADR-0001: Initial tech choices

- Status: Accepted
- Date: 2026-12-12

## Context
This is an investment-account assistant for people working in the US on an H-1B visa. The first user is me, and the code lives in a public repo. The main goal is to practice AI engineering, with roughly 10 to 16 hours a week. Guiding principle: build the AI parts myself to learn them; for everything else, pick something familiar or managed, so the time goes to AI.

## Decision

| Area | Choice | Main reason | Not chosen |
| --- | --- | --- | --- |
| Repository | One monorepo: `backend/`, `frontend/`, `rules/`, `evals/`, `docs/` | API changes and regenerated frontend types land in one PR; one link for the portfolio; Claude Code sees both sides; Render and Vercel can each deploy from a subfolder | Separate frontend and backend repos |
| Backend | Python + FastAPI | The AI ecosystem lives in Python; Pydantic generates an OpenAPI spec, so frontend types can be generated | Full-stack Next.js |
| Frontend | React (Vite, TypeScript), mobile-first PWA | Most familiar; can be added to the home screen and upload photos straight from the camera | Native app |
| Build order | CLI first in Stage 1, UI in Stage 2 | Get the calculators, tool use and evals working end to end first | Starting with a web app |
| Models | Claude as primary, OpenAI for comparison | Compare on the same eval set and choose models with data | A single provider |
| Model layer | Self-written unified interface with per-provider adapters | Learn how tool use differs between providers; record cost and latency | LiteLLM |
| Database | Postgres + pgvector, hosted on Neon | Business data and vectors in one place, enabling hybrid search; wakes up automatically after idling | Supabase (free tier pauses after 7 days idle) |
| Auth | Clerk + Google sign-in | No passwords stored, which reduces security responsibility for sensitive data | Own username/password, FastAPI-Users (maintenance mode) |
| Backend hosting | Render | Prior experience; background jobs run on the same instance at first | Railway |
| Frontend hosting | Vercel | Auto-deploys on push to GitHub | |
| File storage | Cloudflare R2 | Keep files out of the database; paystubs auto-delete after 1 day | Storing in Postgres, S3 |

## Trade-offs and risks
Services are spread across five platforms (Vercel, Render, Neon, Clerk, R2), each with its own configuration and billing. Every choice sits behind a standard interface (Postgres, S3-compatible storage, JWT), so swapping any of them later should be straightforward.

## When to revisit
When the tool actually opens to other users (Phase 2), review cost and hosting choices again.
