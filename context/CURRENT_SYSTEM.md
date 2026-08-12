# CURRENT_SYSTEM.md

# Assessment Authoring AI — Current State

Version: 1.0

This document is curated from the output of the Repository Intelligence Agent
(`reports/current_system.md`). Regenerate it with:

```bash
python -m agents.repository_intelligence --repo . --out reports
```

---

# What Is Built Today

TalHelix is a Python 3.11+ / FastAPI / Pydantic v2 platform that transforms a
natural-language request into a validated, platform-compatible assessment JSON.
A Next.js frontend (`frontend/`) consumes the API.

## Stack

- Backend: Python 3.11+, FastAPI, Pydantic v2, uvicorn.
- LLM providers: pluggable abstraction (`src/providers/`) — Mock (default),
  Gemini, OpenAI, Anthropic, DeepSeek, OpenRouter, Google.
- Prompts: external, versioned source under `context/prompts/`, loaded via
  `src/prompts/` (loader, registry, renderer).
- Frontend: Next.js + Tailwind (`frontend/`), with an agent-processing panel.
- Tests: `pytest` under `tests/unit/`; CI in `.github/workflows/ci.yml`.

## Repository Totals (agent scan)

- Files scanned: 188
- Lines of code (approx): 30 005
- Top-level packages: `src`, `agents`, `tests`
- Entry points: `src/main.py` (uvicorn), `src/api/router.py` (FastAPI at `/api/v1/`)

---

# Engineering Pipeline (Current Orchestration)

The core is a sequential, gate-ordered stage pipeline
(`src/engineering/pipeline.py`) owned by `src/engineering/stages/`:

`intent -> planning -> research -> acquisition -> algorithm -> metadata ->
questions -> reference -> boilerplate -> test_cases -> hidden_tests ->
stress_tests -> review -> assembly -> validation -> package`

Stage preconditions are enforced by `src/engineering/gates.py`. Every stage owns
exactly one artifact and is provider-routable (`src/engineering/router.py`).
The v1 monolithic `GenerationPipeline` is preserved as a backward-compatible
alias in `src/orchestrator/`.

Supporting packages:

- `src/models/` — Pydantic domain models.
- `src/validators/` — schema, consistency, executor, assessment, v2 validation.
- `src/generators/` — agent contracts and the reference/planner/research agents.
- `src/api/` — FastAPI app, envelope, router.

---

# Known Findings

1. **Import cycles (6 detected).** All cycles funnel through
   `src/providers.mock -> src.engineering.stages.reference ->
   src.generators.{reference,problem_coder,base} -> src.providers`. The runtime
   circular-import error is reproducible when importing `src.generators` before
   the rest of the stack. This is the top architecture finding.
2. **Mock-provider dispatch ordering.** In `src/providers/mock.py` the planner
   branch (`"blueprint" in all_text`) is matched before the question branch,
   and `QUESTION_GENERATOR.md` contains the word "blueprint", so question
   requests are routed to the planner (see the dry-run failure below).
3. **`_parse_assignments` over-matching.** It scans the entire rendered prompt
   (request appears twice plus a static example), producing 8 blueprint entries
   for a 3-question request.
4. **Dry-run gate deadlock.** The pipeline eval dry-run fails at the
   `test_cases` gate because questions get no examples, so reference solutions
   can never verify (`reference_verified=False`).

End of CURRENT_SYSTEM.md
