# TARGET_ARCHITECTURE.md

# TalHelix AI Assessment Author — v2.0 Architecture

Version: 2.0

Status: Target (supersedes `SYSTEM_ARCHITECTURE.md` v1.0)

---

# Purpose

This document defines the target architecture of TalHelix v2.0: an
enterprise-grade AI Assessment Authoring Platform following the pipeline

**Research -> Reason -> Author -> Validate**.

It supersedes the v1 system architecture. Existing working modules are mapped
into the new layers rather than rewritten. Documentation wins; when code and
this document disagree, this document is authoritative.

---

# Architectural Principles

- AI-first, deterministic validation.
- Extend the existing system; never replace working architecture without justification.
- Every layer owns exactly one responsibility.
- Modules communicate through structured contracts, never raw text.
- Prompts are external, versioned source (`context/prompts/`).
- Validation is mandatory and deterministic; never bypassed.
- Multi-provider LLM abstraction (Gemini, OpenAI, Anthropic, Groq, Cerebras, Ollama, Mock).
- Discovery before development: the Repository Intelligence Agent runs first.

---

# Repository Intelligence (Pre-Development)

Every engineering session begins with the **Repository Intelligence Agent**
(`agents/repository_intelligence/`), not with code generation.

```
Developer
    │
    ▼
Repository Intelligence Agent
    │        scans the repository
    ▼
Architecture Analyzer
    │        maps current modules → target v2.0 layers
    ▼
Gap Analyzer
    │        IMPLEMENTED / PARTIAL / STUB / MISSING
    ▼
Task Planner
    │        ordered milestones + backlog + acceptance criteria
    ▼
Execution Plan (reports/)
    │
    ▼
Master Orchestrator  ← development begins only after the plan is accepted
```

Run it with:

```bash
python -m agents.repository_intelligence --repo . --out reports
```

It emits `current_system.md`, `gap_analysis.md`, and `execution_plan.md`
(plus JSON) into the output directory.

---

# High-Level Flow

```
                              USER
                                │
                                ▼
                     Next.js / FastAPI API
                                │
                                ▼
                      MASTER ORCHESTRATOR
                       (LangGraph State)
                                │
        ┌───────────────────────┼───────────────────────┐
        ▼                       ▼                       ▼
  LAYER 1                  LAYER 2                  LAYER 3
  Request                  Knowledge &              Assessment
  Understanding            Research                 Authoring
        │                       │                       │
        └───────────────────────┼───────────────────────┘
                                ▼
                        LAYER 4 — QUALITY ASSURANCE
                                │
                                ▼
                         TalHelix JSON
                                │
                                ▼
                       TalHelix Portal
```

---

# Layer 1 — Request Understanding

Converts a natural-language request into a resolved, platform-aware assessment
specification.

| Target module | Target path | Current mapping | Status |
| --- | --- | --- | --- |
| Intent Analyzer | `src/research/intent_analyzer.py` | `src/engineering/stages/intent.py` | Implemented |
| Entity Extractor | `src/research/entity_extractor.py` | `src/engineering/stages/extractors.py` | Implemented |
| Platform Resolver | `src/research/platform_resolver.py` | `src/engineering/stages/acquire/repositories.py` | Implemented |
| Problem Identifier | `src/research/problem_lookup.py` | `src/engineering/problems.py` | Implemented |
| Assessment Planner | `src/research/assessment_planner.py` | `src/engineering/stages/planning.py` | Partial |

Outputs: platform, problem id, difficulty, source, language, assessment type.

---

# Layer 2 — Knowledge & Research

Resolves the referenced problem through external sources, retrieves context, and
builds an **Educational Knowledge Package** — original title, difficulty, tags,
constraints, editorial summary, expected algorithm, time/space complexity, edge
cases, learning objectives. **No copyrighted wording is retained.**

| Target module | Target path | Current mapping | Status |
| --- | --- | --- | --- |
| Problem Resolver | `src/research/problem_resolver.py` | `src/engineering/stages/research.py` | Implemented |
| LeetCode Adapter | `src/knowledge/leetcode/adapter.py` | — | Missing |
| HackerRank Adapter | `src/knowledge/hackerrank/adapter.py` | — | Missing |
| GFG Adapter | `src/knowledge/gfg/adapter.py` | — | Missing |
| Context Retrieval Engine | `src/research/context_collector.py` | `src/engineering/stages/acquisition.py` | Implemented |
| Algorithm Understanding Agent | `src/research/algorithm_extractor.py` | `src/engineering/stages/algorithm.py` | Implemented |
| Educational Knowledge Builder | `src/research/knowledge_builder.py` | — | Missing |

External knowledge sources: LeetCode, HackerRank, GeeksForGeeks, Codeforces,
AtCoder, CSES, SPOJ, company interview archives, the internal TalHelix question
bank, organization templates, prompt library, vector database, editorial
knowledge base.

---

# Layer 3 — Assessment Authoring

Authors an original, faithful assessment from the knowledge package.

| Target module | Target path | Current mapping | Status |
| --- | --- | --- | --- |
| Story Generator | `src/authoring/story_generator.py` | — | Missing |
| Question Writer | `src/authoring/question_author.py` | `src/engineering/stages/questions.py` | Implemented |
| Example Generator | `src/authoring/example_generator.py` | — | Missing |
| Constraint Generator | `src/authoring/constraint_generator.py` | — | Missing |
| Explanation Generator | `src/authoring/explanation_generator.py` | — | Missing |
| Starter Code Generator | `src/authoring/starter_code_generator.py` | `src/engineering/stages/boilerplate.py` | Implemented |
| Reference Solution Generator | `src/authoring/reference_solution_generator.py` | `src/engineering/stages/reference.py` | Implemented |
| Testcase Generator | `src/authoring/testcase_generator.py` | `src/engineering/stages/tests.py` | Implemented |
| Hidden Test Generator | `src/authoring/hidden_test_generator.py` | `src/engineering/stages/hidden_tests.py` | Implemented |
| Complexity Analyzer | `src/authoring/complexity_analyzer.py` | `src/engineering/stages/algorithm.py` | Implemented |
| Assessment JSON Builder | `src/authoring/assessment_json_builder.py` | `src/engineering/stages/assembly.py` | Partial |

---

# Layer 4 — Quality Assurance

Validates, executes, scores, and releases.

| Target module | Target path | Current mapping | Status |
| --- | --- | --- | --- |
| Schema Validator | `src/validators/schema_validator.py` | `src/validators/schema.py` | Implemented |
| Compilation Validator | `src/execution/compiler.py` | — | Missing |
| Reference Solution Executor | `src/execution/testcase_runner.py` | `src/validators/executor.py` | Implemented |
| Hidden Test Executor | `src/execution/hidden_test_executor.py` | `src/engineering/stages/stress_tests.py` | Implemented |
| Coverage Analyzer | `src/execution/coverage.py` | — | Missing |
| Difficulty Validator | `src/validators/difficulty_validator.py` | — | Missing |
| Quality Scorer | `src/validators/quality_scorer.py` | `src/validators/v2.py` | Implemented |
| Originality Checker | `src/originality/semantic_similarity.py` | — | Missing |
| Release Manager | `src/validators/release_manager.py` | `src/engineering/stages/package.py` | Implemented |

---

# Master Orchestrator (LangGraph State)

The v2.0 target uses **LangGraph** for event-driven, stateful orchestration.
Today orchestration is a sequential stage runner
(`src/engineering/pipeline.py`, ~186 LOC). The LangGraph migration is tracked
as an architecture task; the existing gates (`src/engineering/gates.py`) are
the state-precondition contract.

---

# Supporting Services

| Service | Target path | Current mapping | Status |
| --- | --- | --- | --- |
| LLM Provider Layer | `src/providers/` | `src/providers/*` (mock, gemini, openai, anthropic, deepseek, openrouter, google) | Implemented |
| Prompt Library | `context/prompts/` | `src/prompts/` (loader, registry, renderer) | Implemented |
| Vector Layer | `src/vector/` (pgvector / Qdrant / Pinecone) | — | Missing |
| Storage Layer | `src/storage/` (PostgreSQL / Redis / Object Storage) | `config.postgres_dsn` only | Missing |
| Observability | `src/observability/` (LangSmith / OpenTelemetry) | — | Missing |
| Caching | `src/cache/` (Redis) | — | Missing |

Vector stores: algorithms, patterns, company questions, prompt embeddings,
previous assessments. Redis caches: LeetCode metadata, editorial summaries,
prompt outputs, generated boilerplates.

---

# Target File Structure

```
src/
├── research/
│   ├── platform_resolver.py
│   ├── problem_lookup.py
│   ├── context_collector.py
│   ├── editorial_parser.py
│   ├── algorithm_extractor.py
│   ├── complexity_extractor.py
│   └── knowledge_builder.py
├── authoring/
│   ├── story_generator.py
│   ├── question_author.py
│   ├── example_generator.py
│   ├── constraint_generator.py
│   └── explanation_generator.py
├── execution/
│   ├── compiler.py
│   ├── sandbox.py
│   ├── testcase_runner.py
│   └── coverage.py
├── originality/
│   ├── semantic_similarity.py
│   ├── plagiarism_checker.py
│   └── story_rewriter.py
├── vector/
│   ├── embeddings.py
│   ├── retrieval.py
│   └── cache.py
└── knowledge/
    ├── leetcode/
    ├── hackerrank/
    ├── gfg/
    ├── codeforces/
    ├── cses/
    └── talhelix/
agents/
└── repository_intelligence/     ← Repository Intelligence Agent (implemented)
context/
├── prompts/
│   └── repository/REPOSITORY_INTELLIGENCE.md
└── (architecture docs)
```

The current `src/engineering/`, `src/generators/`, `src/validators/`,
`src/providers/`, `src/prompts/`, and `src/api/` packages continue to own the
working implementations; the new structure is reached incrementally through the
execution plan, never by a destructive rewrite.

---

# Architecture Deliverables Index

| Deliverable | Location |
| --- | --- |
| Current state | `reports/current_system.md` (agent-generated) |
| Gap analysis | `reports/gap_analysis.md` (agent-generated) |
| Execution plan | `reports/execution_plan.md` (agent-generated) |
| Curated current system | `context/CURRENT_SYSTEM.md` |
| Curated gap analysis | `context/GAP_ANALYSIS.md` |
| Target architecture | `context/TARGET_ARCHITECTURE.md` (this document) |

End of TARGET_ARCHITECTURE.md
