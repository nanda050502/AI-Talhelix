# Assessment Authoring AI

AI-native coding assessment authoring platform that transforms a natural language request into a validated, platform-compatible assessment JSON.

## Stack

Python 3.11+, FastAPI, Pydantic v2, deterministic validator layer, pluggable LLM providers (Mock, Google Gemini, OpenAI, Anthropic).

## Source of Truth

All behavior is driven by the canonical specs in [`context/`](context/):

- `context/DOMAIN_MODEL.md` — canonical entities and ubiquitous language
- `context/DATABASE_ARCHITECTURE.md` — persistence contracts
- `context/API_SPECIFICATION.md` — API envelope and endpoints
- `context/prompts/` — prompt library (treated as versioned source)

If code and documentation disagree, documentation wins.

## Layout

```
src/
  core/        shared constants, base entity
  models/      Pydantic domain models
  prompts/     prompt registry, loader, renderer
  providers/   LLM provider abstraction (mock, gemini, openai, anthropic)
  generators/  intent/planner/question/starter/testcase agents
  reviewers/   review agents
  validators/  schema, consistency, assessment validators
  orchestrator/ pipeline orchestration
  api/         FastAPI application
tests/         unit tests + fixtures
```

## Run

```bash
python -m pip install -e .[dev]
python -m src.main                 # http://localhost:8000
```

API base URL: `/api/v1/`. Endpoints: `/health`, `/pipeline/status`, `/generate-assessment`, `/validate`, `/review`.

By default the app uses the deterministic Mock provider (no API keys required). To use a real model set `GEMINI_API_KEY`, `OPENAI_API_KEY`, or `ANTHROPIC_API_KEY` and `DEFAULT_PROVIDER` in `.env`.

## Tests

```bash
python -m pytest tests -q
```
