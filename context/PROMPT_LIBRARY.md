# PROMPT_LIBRARY.md

Assessment Authoring AI

Version 1.0

Canonical Prompt Registry

Status

Production

---

# Purpose

This document is the authoritative registry of every AI prompt used by
the Assessment Authoring Platform.

It serves as the central index for all prompt assets.

Actual prompt implementations live under

/context/prompts/

This file defines

Prompt identity

Purpose

Owner

Inputs

Outputs

Dependencies

Version

Lifecycle

---

# Prompt Philosophy

One prompt.

One responsibility.

Every prompt should solve exactly one problem.

Prompt chaining is preferred over large monolithic prompts.

---

# Prompt Directory

context/

└── prompts/

    ├── intent/

    ├── planner/

    ├── metadata/

    ├── questions/

    ├── constraints/

    ├── boilerplate/

    ├── solutions/

    ├── samples/

    ├── hidden-tests/

    ├── editorial/

    ├── validation/

    ├── export/

    ├── optimization/

    ├── review/

    └── shared/

---

# Prompt Registry

Every prompt includes

Prompt ID

Prompt Name

Version

Owner

Purpose

Input Schema

Output Schema

Dependencies

Target Agent

Supported Models

Evaluation Score

Approval Status

---

# Prompt Categories

Intent Understanding

Assessment Planning

Metadata Generation

Question Generation

Constraint Generation

Starter Code Generation

Reference Solution Generation

Sample Test Generation

Hidden Test Generation

Editorial Generation

Validation

JSON Export

Review

Optimization

Shared Components

---

# Intent Prompts

Directory

/context/prompts/intent/

Files

INTENT_ANALYZER.md

INTENT_NORMALIZER.md

INTENT_VALIDATOR.md

Purpose

Understand natural language requests.

Output

Structured Intent Object.

---

# Planner Prompts

Directory

/context/prompts/planner/

Files

ASSESSMENT_PLANNER.md

MARKS_ALLOCATOR.md

TOPIC_DISTRIBUTOR.md

DIFFICULTY_PLANNER.md

Purpose

Generate assessment blueprint.

---

# Metadata Prompts

Directory

/context/prompts/metadata/

Files

TITLE_GENERATOR.md

DESCRIPTION_GENERATOR.md

TAG_GENERATOR.md

INSTRUCTION_GENERATOR.md

---

# Question Prompts

Directory

/context/prompts/questions/

Files

QUESTION_GENERATOR.md

QUESTION_REWRITER.md

QUESTION_REGENERATOR.md

QUESTION_REVIEWER.md

QUESTION_OPTIMIZER.md

QUESTION_CLASSIFIER.md

---

# Constraint Prompts

Directory

/context/prompts/constraints/

Files

CONSTRAINT_GENERATOR.md

COMPLEXITY_ESTIMATOR.md

BOUNDARY_ANALYZER.md

---

# Boilerplate Prompts

Directory

/context/prompts/boilerplate/

Files

CPP_STARTER.md

JAVA_STARTER.md

PYTHON_STARTER.md

GO_STARTER.md

JAVASCRIPT_STARTER.md

---

# Solution Prompts

Directory

/context/prompts/solutions/

Files

CPP_SOLUTION.md

JAVA_SOLUTION.md

PYTHON_SOLUTION.md

GO_SOLUTION.md

---

# Sample Test Prompts

Directory

/context/prompts/samples/

Files

SAMPLE_GENERATOR.md

EXPLANATION_GENERATOR.md

---

# Hidden Test Prompts

Directory

/context/prompts/hidden-tests/

Files

BOUNDARY_TESTS.md

CORNER_TESTS.md

MAX_TESTS.md

PERFORMANCE_TESTS.md

RANDOM_TESTS.md

REGRESSION_TESTS.md

---

# Editorial Prompts

Directory

/context/prompts/editorial/

Files

EDITORIAL_WRITER.md

COMPLEXITY_EXPLAINER.md

VISUAL_EXPLANATION.md

COMMON_MISTAKES.md

---

# Validation Prompts

Directory

/context/prompts/validation/

Files

QUESTION_VALIDATOR.md

JSON_VALIDATOR.md

CONSTRAINT_VALIDATOR.md

SOLUTION_VALIDATOR.md

TEST_VALIDATOR.md

ASSESSMENT_VALIDATOR.md

---

# Export Prompts

Directory

/context/prompts/export/

Files

JSON_EXPORT.md

MARKDOWN_EXPORT.md

PDF_EXPORT.md

---

# Review Prompts

Directory

/context/prompts/review/

Files

REVIEW_ASSISTANT.md

QUALITY_ANALYZER.md

CONSISTENCY_CHECKER.md

---

# Optimization Prompts

Directory

/context/prompts/optimization/

Files

PROMPT_OPTIMIZER.md

TOKEN_OPTIMIZER.md

COST_OPTIMIZER.md

MODEL_ROUTER.md

---

# Shared Prompt Components

Directory

/context/prompts/shared/

Contains reusable prompt fragments.

Examples

Role Definitions

JSON Rules

Formatting Rules

Validation Rules

Complexity Rules

Language Rules

Business Rules

Instead of duplicating these sections,
prompts reference shared fragments.

---

# Prompt Dependencies

Example

Question Generator

↓

Constraint Generator

↓

Starter Code

↓

Solutions

↓

Tests

↓

Validation

↓

Export

Dependencies must remain acyclic.

---

# Prompt Ownership

Every prompt has

Primary Owner

Reviewer

Approval Date

Current Version

Evaluation Status

---

# Prompt Approval States

Draft

Review

Testing

Approved

Production

Deprecated

Archived

---

# Prompt Evaluation

Each prompt is periodically tested against

Regression Dataset

Benchmark Dataset

Edge Cases

Production Failures

Metrics

Success Rate

Latency

Cost

Consistency

Human Rating

---

# Prompt Versioning

Semantic Versioning

Major

Breaking behavior

Minor

Improved reasoning

Patch

Grammar

Formatting

Documentation

---

# Prompt Storage

Store prompts as Markdown.

Never hardcode prompts inside application source code.

Prompts are first-class project assets.

---

# Future Prompt Categories

Interview Simulation

Adaptive Difficulty

Contest Creation

Rubric Generation

Skill Gap Analysis

Learning Path Recommendation

Hiring Assessment

AI Pair Reviewer

Voice Assessment

Visual Programming

---

# Final Principle

The Prompt Library is the operational brain of the Assessment Authoring Platform.

The registry identifies every production prompt.

Individual prompt files contain implementation details.

Together they form a modular, versioned, testable, and maintainable AI ecosystem.

End of PROMPT_LIBRARY.md