# REPOSITORY_STRUCTURE.md

# Assessment Authoring AI

Version: 1.0

Authoritative Repository Specification

---

# Purpose

This document defines the complete repository structure for the Assessment Authoring AI platform.

Every directory exists for a specific purpose.

Every file has a defined ownership.

Every AI coding agent must follow this document when creating, modifying, or reorganizing the repository.

Code generation that violates this structure should be considered incorrect.

---

# Repository Philosophy

The repository is organized around domains, not technologies.

Features own their code.

Prompts own their prompt definitions.

Schemas own their schemas.

Documentation owns product knowledge.

Business logic remains independent from infrastructure.

No folder should become a miscellaneous storage location.

---

# Top-Level Repository Layout

```
assessment-authoring-ai/
│
├── docs/
├── prompts/
├── schemas/
├── templates/
├── knowledge/
├── packages/
├── apps/
├── services/
├── infrastructure/
├── scripts/
├── tests/
├── examples/
├── generated/
├── storage/
├── tools/
├── .github/
├── .vscode/
├── package.json
├── pnpm-workspace.yaml
├── turbo.json
├── README.md
└── LICENSE
```

---

# docs/

Purpose

Human-readable documentation.

Contains all architectural and product specifications.

Example

```
docs/

architecture/
product/
database/
deployment/
api/
security/
style-guide/
decisions/
roadmap/
```

Never store executable code here.

---

# prompts/

Purpose

Stores every AI prompt used by the platform.

Prompts are treated as version-controlled source code.

Structure

```
prompts/

assessment-planner/
question-generator/
metadata-generator/
boilerplate-generator/
solution-generator/
constraint-generator/
difficulty-estimator/
validator/
json-export/
editorial/
review/
shared/
system/
```

Every prompt folder contains

```
README.md

system.md

developer.md

examples.md

evaluation.md

versions/

tests/
```

---

# schemas/

Purpose

Contains all JSON schemas.

Example

```
schemas/

assessment.schema.json

question.schema.json

testcase.schema.json

starter-code.schema.json

solution.schema.json

validation.schema.json

metadata.schema.json

prompt.schema.json
```

Schemas must never be duplicated.

---

# templates/

Purpose

Reusable content templates.

Structure

```
templates/

assessment/

coding/

mcq/

sql/

system-design/

question/

examples/

editorial/

exports/
```

Templates are reusable inputs.

Generated content is never stored here.

---

# knowledge/

Purpose

Knowledge base used by AI.

Example

```
knowledge/

algorithms/

difficulty/

languages/

constraints/

patterns/

best-practices/

education/

taxonomy/

rubrics/

learning-outcomes/
```

Knowledge files should remain deterministic.

---

# apps/

Purpose

Frontend applications.

Example

```
apps/

web/

admin/

documentation/
```

Each application owns

UI

Routing

Authentication

Views

Local state

No business logic.

---

# packages/

Purpose

Reusable libraries.

Example

```
packages/

ui/

types/

config/

logger/

utils/

sdk/

validators/

ai/

database/

api-client/
```

Packages must remain framework-independent.

---

# services/

Purpose

Domain services.

Structure

```
services/

assessment/

questions/

boilerplates/

solutions/

validation/

difficulty/

json-export/

templates/

review/
```

Each service owns

Controllers

Business logic

Validators

Mappers

Models

Never access another service's internal implementation.

---

# infrastructure/

Purpose

Technical infrastructure.

Example

```
infrastructure/

database/

cache/

queue/

storage/

monitoring/

providers/

authentication/

authorization/
```

No business logic belongs here.

---

# generated/

Purpose

Temporary AI-generated artifacts.

Structure

```
generated/

sessions/

drafts/

exports/

reports/

logs/
```

Contents may be regenerated at any time.

Do not treat generated output as source code.

---

# storage/

Purpose

Local storage during development.

Contains

SQLite

Uploads

Cached prompts

Temporary exports

Development fixtures

Ignored in production.

---

# scripts/

Purpose

Automation scripts.

Examples

```
scripts/

bootstrap/

migration/

cleanup/

seed/

benchmark/

lint/

release/
```

Scripts should be idempotent.

---

# tests/

Purpose

Repository-wide testing.

Structure

```
tests/

unit/

integration/

e2e/

fixtures/

performance/

prompt/

validation/
```

Every service should have corresponding tests.

---

# examples/

Purpose

Reference examples.

Examples

```
examples/

assessment/

questions/

json/

prompts/

imports/

exports/
```

These examples serve as documentation and regression references.

---

# tools/

Purpose

Developer productivity tools.

Examples

```
tools/

prompt-inspector/

schema-viewer/

json-validator/

testcase-viewer/

assessment-diff/

playground/
```

Tools are optional and independent.

---

# .github/

Contains

Workflows

Issue templates

Pull request templates

Release automation

Security policies

---

# Naming Conventions

Directories

kebab-case

Examples

```
question-generator

json-export

difficulty-analyzer
```

Files

kebab-case

Examples

```
assessment-planner.ts

json-export.service.ts

difficulty-validator.ts
```

Classes

PascalCase

```
AssessmentPlanner

QuestionGenerator

ValidationEngine
```

Functions

camelCase

```
generateAssessment()

buildQuestion()

validateSchema()

exportJson()
```

Constants

UPPER_SNAKE_CASE

```
DEFAULT_TIMEOUT

MAX_QUESTIONS

SUPPORTED_LANGUAGES
```

---

# Ownership Rules

Every directory must have a clear owner.

Example

```
services/questions/

Owner

Question Generation Team

Responsibilities

Question lifecycle

Validation

Metadata

Mapping

Dependencies

Schemas

Prompt Library
```

Ownership prevents uncontrolled architectural drift.

---

# Import Rules

Allowed

```
apps

↓

services

↓

packages

↓

infrastructure
```

Forbidden

```
services

↓

apps
```

No circular dependencies.

---

# Documentation Requirements

Every major directory contains

```
README.md
```

Describing

Purpose

Responsibilities

Public interfaces

Dependencies

Examples

Known limitations

---

# Repository Standards

No duplicated logic.

No duplicated prompts.

No duplicated schemas.

No hardcoded secrets.

No generated files committed unless explicitly required.

Every module must expose a documented public interface.

---

# Versioning

Version

Prompts

Schemas

Templates

Knowledge

APIs

Documentation

independently.

Avoid repository-wide version coupling.

---

# Future Expansion

The structure must support future additions without reorganization.

Potential additions

AI Agents

Workflow Engine

Plugin Marketplace

Marketplace Templates

Assessment Analytics

Multi-Tenant Support

Enterprise Features

LLM Fine-Tuning Assets

Evaluation Pipelines

Model Benchmarks

---

# Final Principle

The repository itself is part of the architecture.

A well-organized repository reduces cognitive load, improves AI code generation quality, simplifies onboarding, and enables long-term maintainability.

Every file should have one purpose.

Every directory should have one responsibility.

If a file does not clearly belong somewhere, create a better structure rather than creating a miscellaneous folder.

End of REPOSITORY_STRUCTURE.md