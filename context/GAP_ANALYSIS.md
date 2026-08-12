# GAP_ANALYSIS.md

# Assessment Authoring AI — Gap Analysis vs TalHelix v2.0

Version: 1.0

Curated from the Repository Intelligence Agent (`reports/gap_analysis.md`).
Regenerate with:

```bash
python -m agents.repository_intelligence --repo . --out reports
```

---

# Coverage Summary

Target manifest: 40 modules across the v2.0 architecture.

| Status | Count | % |
| --- | ---: | ---: |
| IMPLEMENTED | 22 | 55.0% |
| PARTIAL | 2 | 5.0% |
| STUB | 0 | 0.0% |
| MISSING | 16 | 40.0% |
| Completeness (impl + partial) | 24 | 60.0% |

---

# Missing Modules (16)

## Layer 2 — Knowledge & Research
- **LeetCode Adapter** — `src/knowledge/leetcode/adapter.py` (high complexity)
- **HackerRank Adapter** — `src/knowledge/hackerrank/adapter.py` (high)
- **GeeksForGeeks Adapter** — `src/knowledge/gfg/adapter.py` (high)
- **Educational Knowledge Builder** — `src/research/knowledge_builder.py` (high)

## Layer 3 — Assessment Authoring
- **Story Generator** — `src/authoring/story_generator.py`
- **Example Generator** — `src/authoring/example_generator.py`
- **Constraint Generator** — `src/authoring/constraint_generator.py`
- **Explanation Generator** — `src/authoring/explanation_generator.py`

## Layer 4 — Quality Assurance
- **Compilation Validator** — `src/execution/compiler.py` (medium)
- **Coverage Analyzer** — `src/execution/coverage.py` (medium)
- **Difficulty Validator** — `src/validators/difficulty_validator.py` (medium)
- **Originality Checker** — `src/originality/semantic_similarity.py`

## Supporting Services
- **Vector Layer** — `src/vector/` (pgvector / Qdrant / Pinecone) (high)
- **Storage Layer** — `src/storage/` (PostgreSQL / Redis / Object Storage) (high)
- **Observability** — `src/observability/` (LangSmith / OpenTelemetry) (high)
- **Caching** — `src/cache/` (Redis)

---

# Partially Implemented (2)

| Module | Current match | Note |
| --- | --- | --- |
| Assessment Planner | `src/engineering/stages/planning.py` (30 LOC) | Thin for the target responsibility |
| Assessment JSON Builder | `src/engineering/stages/assembly.py` (35 LOC) | Thin delegator |

---

# Implemented Core (22)

All of LAYER 1 is present (intent, extractors, platform/acquisition,
problem lookup). Layer 3's authoring engine (questions, boilerplate, reference,
tests, hidden tests, complexity) is implemented. Layer 4's schema validation,
executor, stress/hidden execution, quality scorer, and release packaging are
implemented. The provider layer, prompt library, and sequential orchestrator
are implemented.

---

# Architecture Findings (not tasks)

1. **Circular imports (6).** `src/providers.mock <-> src.engineering.stages.reference
   <-> src.generators.{base,reference,problem_coder}`. Fix the import ordering
   as part of the LangGraph orchestration migration.
2. **Mock provider dispatch** routes question prompts to the planner branch
   (`QUESTION_GENERATOR.md` contains "blueprint"). Reorder dispatch to check
   prompt IDs before generic keywords.
3. **Blueprint count inflation.** `_parse_assignments` in the mock provider
   scans the full rendered prompt; scope it to the raw user request.
4. **Dry-run gate deadlock.** The `test_cases` gate requires `reference_verified`,
   which is only produced inside the same stage; questions without examples can
   never verify.

---

# Priorities

1. Fix the four architecture findings (unblock the dry-run).
2. Layer 2 adapters + knowledge builder (needed for referenced-problem imports).
3. Layer 3 authoring gaps (story, example, constraint, explanation generators).
4. Layer 4 gaps (compiler, coverage, difficulty, originality).
5. Supporting services (vector, storage, observability, caching) and the
   LangGraph orchestrator.

End of GAP_ANALYSIS.md
