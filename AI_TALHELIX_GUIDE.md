# AI Talhelix — Assessment Authoring AI

*A clear map of what lives where, how the whole thing works, and how it plugs into the Talhelix portal.*

---

## 1. What is this?

A backend **AI engine + web studio** that turns a plain-English request into a **validated, platform-compatible coding assessment** (JSON) — ready to be imported into a proctoring/assessment platform (SEB lockdown, timer, passing score, questions, starter code, and test cases).

- **Backend** — FastAPI + Pydantic v2 pipeline with pluggable LLM providers (Mock / Gemini / OpenAI / Anthropic) and a *deterministic* validation layer.
- **Frontend** — Next.js + TypeScript + Tailwind ("Aurora Studio"): dark/light theme, gradient chat input, animated AI-processing stepper, rich assessment viewer.
- **Specs** — everything is driven by canonical docs in `context/` (the source of truth).

---

## 2. Project map (what is what)

### Root
| Path | What it is |
|---|---|
| `src/` | The Python backend (FastAPI app). |
| `frontend/` | The Next.js web studio. |
| `context/` | Canonical specs + the **prompt library** (versioned source of truth). |
| `tests/` | 130 backend unit tests + fixtures. |
| `Dockerfile`, `docker-compose.yml` | Container orchestration (API + web + postgres + redis). |
| `.github/workflows/ci.yml` | CI pipeline (ruff + pytest + frontend typecheck/build). |
| `.env.example` | Template of all environment variables. |
| `models/ services/ agents/ utils/` | Empty placeholder dirs (per the master repo philosophy; not yet implemented). |

### Backend (`src/`) — layering
| Module | Responsibility |
|---|---|
| `src/core/` | Base entity + shared enums/constants. |
| `src/models/` | Pydantic domain models (assessment, question, blueprint, review, validation, workflow…). |
| `src/prompts/` | **Prompt engine**: registry, loader, renderer (`{{var}}` interpolation). |
| `src/providers/` | **LLM abstraction**: `base.py` interface + `mock` / `gemini` / `openai` / `anthropic` + `factory.py`. |
| `src/generators/` | Agentic writers: intent analyzer, planner, metadata, question, starter-code, test-case agents. |
| `src/reviewers/` | Review agents (question / starter-code / test-case / assessment). |
| `src/validators/` | **Deterministic quality gates**: schema, consistency, and full-assessment scorer. |
| `src/orchestrator/` | The pipeline that wires generators → validators → result. |
| `src/api/` | FastAPI routes + standard response envelope. |
| `src/config.py` | Settings (env-driven, `.env` supported). |
| `src/main.py` | Entry point (`python -m src.main`). |

### Prompt library (`context/prompts/`) — 32 agent prompts
| Folder | Agents |
|---|---|
| `intent/` | INTENT_ANALYZER, INTENT_NORMALIZER, INTENT_VALIDATOR, REQUIREMENT_EXTRACTOR |
| `planner/` | ASSESSMENT_PLANNER, DIFFICULTY_PLANNER, TOPIC_DISTRIBUTOR, MARKS_ALLOCATOR |
| `questions/` | QUESTION_GENERATOR |
| `starter_code/` | STARTER_CODE_GENERATOR |
| `testcase/` | TESTCASE_GENERATOR, HIDDEN_TEST_GENERATOR |
| `metadata/` | METADATA_GENERATOR |
| `builder/` | ASSESSMENT_JSON_BUILDER |
| `validator/` | ASSESSMENT_VALIDATOR |
| `review/` | ASSESSMENT_REVIEWER, QUESTION_REVIEWER, STARTER_CODE_REVIEWER, TESTCASE_REVIEWER |
| `orchestration/` | PIPELINE_ORCHESTRATOR, WORKFLOW_MANAGER, STATE_MANAGER, ERROR_HANDLER, RETRY_MANAGER, JSON_SCHEMA_VALIDATOR, CONSISTENCY_VALIDATOR, QUALITY_GATE, VALIDATION_ENGINE, FINAL_RELEASE_MANAGER |

> The pipeline actively uses the prompt-*engine* modules; many orchestration prompts are design specs not yet wired into code.

### Frontend (`frontend/src/`)
| Path | What it is |
|---|---|
| `app/page.tsx` | Main studio page: header + theme toggle, input, processing stepper, assessment viewer. |
| `app/globals.css` | Theme tokens (dark/light), aurora background, glassmorphism, keyframes. |
| `components/gradient-chat-input.tsx` | The gradient AI chat input (21st.dev-inspired). |
| `components/agent-processing-states.tsx` | Animated 5-stage pipeline loader. |
| `lib/api.ts` | API client → backend `/api/v1`. |
| `lib/types.ts` | TypeScript mirror of the API contract. |
| `lib/utils.ts` | `cn()` helper. |

### API (`src/api/`) — envelope & endpoints
Every response follows a standard envelope: `{ success, data, metadata, requestId, timestamp }` (and `{ error: { code, message, details } }` on failure).

| Endpoint | Purpose |
|---|---|
| `GET /api/v1/health` | Liveness check. |
| `GET /api/v1/pipeline/status` | Pipeline state. |
| `POST /api/v1/generate-assessment` | **The core call**: send `{ request, organization_id?, provider? }` → get `{ assessment, validation }`. |
| `POST /api/v1/validate` | Validate any assessment payload → quality score + issues. |
| `POST /api/v1/review` | Completeness review of an assessment's questions → per-question findings. |
| `POST /api/v1/execute` | Execute Python code against test cases in the sandboxed subprocess → real pass/fail. |
| `POST /api/v1/generate-assessment/v2` | Engineering-pipeline generation → assessment + engineering package + traceability. |
| `POST /api/v1/validate/v2` | Validate a full engineering package payload. |

---

## 3. How it works (the flow)

```
  User request (English)
        │
        ▼
┌─ Pipeline (src/orchestrator) ─────────────────────────────────────┐
│  1. INTENT      analyze/normalize/validate the request            │
│  2. PLAN        topics, difficulty mix, marks allocation          │
│  3. METADATA    title, description, duration, passing score, SEB  │
│  4. QUESTIONS   problem statements per plan                       │
│  5. STARTER     starter code per language                         │
│  6. TESTCASES   sample + hidden test cases with weights           │
│  7. ASSEMBLE    build the assessment JSON                         │
│  8. VALIDATE    schema + consistency + quality scoring            │
└───────────────────────────────────────────────────────────────────┘
        │  APPROVED (score ≥ 95) or FAILED
        ▼
  Assessment JSON + validation report
```

Key properties:

- **LLM-agnostic** — each generation step calls an LLM through the provider interface. Default is `mock` (deterministic, offline). Switch to real AI with one env var.
- **Deterministic gate** — no matter which LLM wrote the content, the validator *always* enforces schema and quality rules. This is what makes the output trustworthy.
- **Never garbage-in** — if validation fails, the API returns `FAILED` with a message instead of silently shipping bad JSON.

---

## 4. How this helps the Talhelix portal

Talhelix (your assessment/proctoring portal) gets a **self-service content engine**:

1. **Author assessments in minutes, not days** — a recruiter/trainer types "3-question Python DSA assessment for senior devs" and gets a complete, validated assessment instead of hand-writing every question, starter template, and test case.

2. **Consistent, schema-safe import** — output JSON matches the platform's expected format, so it imports cleanly (no manual fixes, no format bugs).

3. **Built-in quality control** — the validation gate (≥95 quality score, weight checks, schema checks) means low-quality or malformed assessments are caught before they reach candidates.

4. **SEB / proctoring ready** — the schema includes `seb_enabled`, time limits, memory limits, submission caps — the exact fields a lockdown-browser assessment needs.

5. **Pluggable AI** — start free with the deterministic Mock provider, then flip to Gemini/OpenAI/Anthropic with your API key; no code changes.

6. **Portal integration surface** — clean REST envelope + `organization_id` on generation means Talhelix can call the API per-tenant, persist the result in its own DB, and later expose export/history via the (future) persistence layer.

7. **Brandable UI** — the Aurora studio (dark/light, gradient input, animated pipeline) can be embedded as the authoring UI or replaced with an iframe/API-only integration.

---

## 5. Current maturity & next steps

| Area | Status |
|---|---|
| Backend pipeline + validation | ✅ Working, 130 tests green |
| Frontend studio | ✅ Builds and renders (dark+light) |
| Docker / CI | ✅ Config present (needs a real `docker compose up` verification) |
| Real-LLM E2E | ⚠️ Providers exist; not yet verified with a live key |
| Review agents in flow | ✅ Completeness review wired to `/review`; LLM verdicts fall back to it |
| Persistence (DB/history) | ❌ Not yet implemented |
| Auth / RBAC | ❌ Not yet implemented |

**Recommended next steps**
1. Verify one real provider E2E (set `DEFAULT_PROVIDER=gemini`, `GOOGLE_API_KEY=…`) and iterate the prompt library until output validates at ≥95.
2. Add the persistence layer so assessments are stored and retrievable per organization.
3. Extend `/execute` beyond Python to the remaining workspace languages (JavaScript, C++, Java, Go).
4. Add auth before exposing to external users.

---

*Docs in `context/` remain the canonical source of truth for behavior; code follows them.*
