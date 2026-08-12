# DOMAIN_MODEL.md

# Assessment Authoring AI

Version: 1.0

Authoritative Domain Model

---

# Purpose

This document defines the canonical business entities of the Assessment Authoring AI platform.

Every service, API, prompt, schema, database table, and UI component must use the terminology and relationships defined here.

No alternative names should exist for the same concept.

This document is the single source of truth for the platform's business language.

---

# Domain Overview

The platform transforms a natural language request into a validated, platform-compatible technical assessment.

The core entities are:

- Assessment
- Question
- Assessment Blueprint
- Topic
- Learning Outcome
- Constraint
- Test Case
- Starter Code
- Reference Solution
- Validation Report
- Prompt
- Template
- Export Job
- Generation Session
- Review
- Organization
- User

---

# Entity: Assessment

## Definition

An Assessment is the highest-level artifact created by the platform.

It represents a complete coding evaluation containing metadata, questions, scoring rules, and export settings.

## Attributes

- id
- title
- description
- durationMinutes
- passingScore
- totalMarks
- difficultyProfile
- assessmentType
- instructions
- visibility
- status
- createdBy
- organizationId
- createdAt
- updatedAt
- version

## Relationships

Assessment

→ contains many Questions

→ has one Assessment Blueprint

→ has many Reviews

→ has one Export Job

→ belongs to one Organization

---

# Entity: Assessment Blueprint

## Definition

A structured plan produced before content generation begins.

The blueprint describes what should be created without containing the final content.

## Attributes

- targetAudience
- duration
- difficultyDistribution
- languageSupport
- topics
- marksDistribution
- estimatedQuestionCount
- learningObjectives
- constraints

## Relationships

One Blueprint

→ produces one Assessment

---

# Entity: Question

## Definition

A single programming problem inside an assessment.

## Attributes

- id
- title
- description
- difficulty
- marks
- expectedTime
- algorithmCategory
- inputFormat
- outputFormat
- explanation
- tags
- hints
- order
- version

## Relationships

Question

→ has many Test Cases

→ has many Starter Codes

→ has many Reference Solutions

→ has many Constraints

→ belongs to one Assessment

---

# Entity: Constraint

## Definition

Defines the valid input boundaries for a question.

Examples

```
1 ≤ N ≤ 100000

0 ≤ arr[i] ≤ 10^9

Time Limit

Memory Limit
```

## Attributes

- type
- expression
- description

---

# Entity: Test Case

## Definition

Represents executable input/output validation for a question.

## Categories

Sample

Hidden

Boundary

Edge

Stress

Randomized

Regression

## Attributes

- id
- input
- expectedOutput
- explanation
- weight
- visibility
- order
- tags

---

# Entity: Starter Code

## Definition

Language-specific boilerplate provided to candidates.

## Attributes

- language
- fileName
- functionSignature
- imports
- code
- version

Supported Languages

Python

Java

C++

Future

JavaScript

Go

Rust

C#

Kotlin

---

# Entity: Reference Solution

## Definition

Official implementation used for validation.

## Attributes

- language
- code
- complexity
- explanation
- version

Requirements

Readable

Correct

Efficient

Deterministic

---

# Entity: Topic

## Definition

Represents a conceptual subject.

Examples

Arrays

Loops

Graphs

Dynamic Programming

Greedy

Recursion

Trees

Strings

Binary Search

---

## Attributes

- id
- name
- parentTopic
- difficultyWeight
- description

---

# Entity: Learning Outcome

Represents an educational objective.

Examples

Implement array traversal.

Apply binary search.

Understand graph traversal.

Analyze time complexity.

---

## Attributes

- id
- description
- bloomLevel

---

# Entity: Difficulty Profile

Represents the expected challenge level.

Levels

Easy

Medium

Hard

Mixed

---

## Attributes

- overallDifficulty
- estimatedSolveTime
- prerequisiteKnowledge

---

# Entity: Prompt

Represents a reusable AI instruction.

## Attributes

- id
- name
- version
- owner
- purpose
- systemPrompt
- developerPrompt
- evaluationScore
- status

---

# Entity: Template

Reusable generation blueprint.

Examples

Intern Assessment

Campus Placement

Beginner Practice

Graph Assessment

Array Assessment

---

## Attributes

- id
- title
- category
- description
- version

---

# Entity: Validation Report

Represents the outcome of automated quality checks.

## Attributes

- id
- overallStatus
- schemaStatus
- compilationStatus
- logicStatus
- difficultyStatus
- duplicateStatus
- exportStatus
- score
- generatedAt

---

# Entity: Export Job

Represents transformation into external formats.

Supported Outputs

Platform JSON

PDF

Markdown

HTML

DOCX

Future

LMS

Moodle

Canvas

Blackboard

---

## Attributes

- id
- format
- status
- outputPath
- exportedAt

---

# Entity: Review

Represents human review before publication.

## Attributes

- reviewer
- status
- comments
- approvedAt

States

Pending

Approved

Rejected

Needs Revision

---

# Entity: Generation Session

Represents one AI generation workflow.

Tracks

Inputs

Prompt versions

LLM provider

Execution time

Retries

Validation results

Outputs

---

## Attributes

- sessionId
- startedAt
- completedAt
- provider
- tokenUsage
- latency
- status

---

# Entity: User

Represents a platform user.

Roles

Administrator

Author

Reviewer

Faculty

Recruiter

Trainer

Organization Admin

---

## Attributes

- id
- name
- email
- role
- organizationId

---

# Entity: Organization

Represents a tenant.

Examples

University

Company

Bootcamp

Training Institute

Hiring Organization

---

## Attributes

- id
- name
- type
- settings
- subscriptionPlan

---

# Aggregate Boundaries

Assessment Aggregate

- Assessment
- Questions
- Blueprint
- Validation Reports
- Reviews
- Export Jobs

Question Aggregate

- Question
- Test Cases
- Constraints
- Starter Codes
- Reference Solutions

Organization Aggregate

- Organization
- Users
- Templates

---

# Entity Relationships

```
Organization
      │
      ▼
Assessment
      │
      ▼
Questions
 ┌────┼───────────────┐
 ▼    ▼               ▼
Tests StarterCode ReferenceSolution
      │
      ▼
Validation Report
      │
      ▼
Export Job
```

---

# Business Rules

An Assessment must contain at least one Question.

A Question must contain at least one Sample Test Case.

A Question must contain at least one Hidden Test Case.

Every Starter Code must compile.

Every Reference Solution must pass all Test Cases.

Validation must succeed before export.

An Assessment cannot be published without approval.

Every Prompt must be versioned.

Every Export Job must reference a validated Assessment.

---

# Ubiquitous Language

The following terms are mandatory across the repository:

Assessment

Question

Blueprint

Test Case

Starter Code

Reference Solution

Constraint

Prompt

Validation Report

Export Job

Generation Session

Organization

Review

Template

No synonyms should be introduced in code, documentation, prompts, or APIs.

---

# Final Principle

The Domain Model is the common language shared by humans, AI agents, services, APIs, databases, and documentation.

Changing an entity or its meaning requires updating this document first.

Every implementation should align with the domain definitions described here.

End of DOMAIN_MODEL.md