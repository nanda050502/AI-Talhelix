# API_SPECIFICATION.md

Assessment Authoring AI

Version 1.0

Authoritative API Contract

Status

Canonical

---

# Purpose

This document defines every public and internal API exposed by the
Assessment Authoring Platform.

The API is the official communication layer between

Frontend

Backend

AI Engine

Workflow Engine

CLI

SDK

Future third-party integrations

Implementation technology is irrelevant.

The API contract is the source of truth.

---

# API Principles

Every endpoint must

Be deterministic

Validate input

Return structured responses

Return structured errors

Support versioning

Support authorization

Be independently testable

Be observable

Never expose internal implementation.

---

# Base URL

/api/v1/

Future versions

/api/v2/

Versioning occurs only for breaking changes.

---

# Authentication

Supported

JWT

OAuth

API Keys

Session Authentication

Future

SSO

SAML

OIDC

---

# Common Headers

Authorization

Content-Type

Accept

X-Request-ID

X-Correlation-ID

X-Client-Version

---

# Standard Success Response

```json
{
  "success": true,
  "data": {},
  "metadata": {},
  "requestId": "",
  "timestamp": ""
}
```

---

# Standard Error Response

```json
{
  "success": false,
  "error": {
    "code": "",
    "message": "",
    "details": []
  },
  "requestId": "",
  "timestamp": ""
}
```

---

# Health APIs

GET

/health

Purpose

Service health.

---

GET

/health/database

Purpose

Database connectivity.

---

GET

/health/ai

Purpose

AI provider health.

---

GET

/health/workflow

Purpose

Workflow engine health.

---

# Assessment APIs

GET

/assessments

Purpose

List assessments.

Supports

Pagination

Sorting

Filtering

Search

---

POST

/assessments

Purpose

Create assessment.

Body

Assessment metadata.

Returns

Assessment object.

---

GET

/assessments/{id}

Returns

Complete assessment.

---

PUT

/assessments/{id}

Purpose

Update assessment.

---

DELETE

/assessments/{id}

Soft delete only.

---

POST

/assessments/{id}/publish

Publishes current version.

---

POST

/assessments/{id}/duplicate

Creates draft copy.

---

GET

/assessments/{id}/versions

Returns

Version history.

---

POST

/assessments/{id}/restore

Restores historical version.

---

# Question APIs

GET

/questions/{id}

---

POST

/questions

---

PUT

/questions/{id}

---

DELETE

/questions/{id}

---

POST

/questions/{id}/duplicate

---

POST

/questions/{id}/regenerate

Triggers AI regeneration.

---

# Starter Code APIs

GET

/questions/{id}/starter-code

---

POST

/questions/{id}/starter-code

---

PUT

/questions/{id}/starter-code/{language}

---

DELETE

/questions/{id}/starter-code/{language}

---

# Reference Solution APIs

GET

/questions/{id}/solutions

---

POST

/questions/{id}/solutions

---

PUT

/questions/{id}/solutions/{language}

---

DELETE

/questions/{id}/solutions/{language}

---

# Test Case APIs

GET

/questions/{id}/tests

---

POST

/questions/{id}/tests

---

PUT

/questions/{id}/tests/{testId}

---

DELETE

/questions/{id}/tests/{testId}

---

POST

/questions/{id}/tests/generate

AI generation endpoint.

---

# Prompt APIs

GET

/prompts

---

GET

/prompts/{id}

---

POST

/prompts

---

PUT

/prompts/{id}

---

POST

/prompts/{id}/approve

---

POST

/prompts/{id}/evaluate

---

GET

/prompts/{id}/versions

---

# Workflow APIs

GET

/workflows

---

GET

/workflows/{id}

---

POST

/workflows

---

POST

/workflows/{id}/pause

---

POST

/workflows/{id}/resume

---

POST

/workflows/{id}/cancel

---

GET

/workflows/{id}/logs

---

GET

/workflows/{id}/events

---

# AI APIs

POST

/ai/intent

Intent understanding.

---

POST

/ai/plan

Assessment planning.

---

POST

/ai/generate

Complete assessment.

---

POST

/ai/questions

Generate questions.

---

POST

/ai/tests

Generate tests.

---

POST

/ai/solutions

Generate solutions.

---

POST

/ai/editorial

Generate explanations.

---

POST

/ai/validate

Run validation.

---

POST

/ai/export

Generate platform JSON.

---

# Validation APIs

POST

/validation/run

---

GET

/validation/{id}

---

GET

/validation/{id}/errors

---

GET

/validation/{id}/warnings

---

# Export APIs

POST

/export/json

---

POST

/export/pdf

---

POST

/export/docx

---

POST

/export/html

---

GET

/export/{id}

---

DELETE

/export/{id}

---

# Template APIs

GET

/templates

---

POST

/templates

---

PUT

/templates/{id}

---

DELETE

/templates/{id}

---

POST

/templates/{id}/clone

---

# Knowledge APIs

GET

/knowledge

---

GET

/knowledge/{id}

---

POST

/knowledge/search

Semantic search.

---

# Analytics APIs

GET

/analytics/dashboard

---

GET

/analytics/workflows

---

GET

/analytics/prompts

---

GET

/analytics/providers

---

GET

/analytics/usage

---

# User APIs

GET

/users/me

---

PUT

/users/me

---

GET

/users

Admin only.

---

POST

/users

---

DELETE

/users/{id}

---

# Organization APIs

GET

/organization

---

PUT

/organization

---

GET

/organization/settings

---

PUT

/organization/settings

---

# Search APIs

GET

/search

Supports

Assessments

Questions

Prompts

Templates

Knowledge

---

# Pagination

```json
{
  "page": 1,
  "pageSize": 20,
  "total": 543,
  "totalPages": 28
}
```

---

# Filtering

Supported

Status

Difficulty

Language

Tags

Author

Created Date

Updated Date

Workflow

Organization

---

# Sorting

Supported

Created

Updated

Difficulty

Name

Duration

Alphabetical

---

# Error Codes

400

Validation Error

401

Unauthorized

403

Forbidden

404

Not Found

409

Conflict

422

Business Rule Violation

429

Rate Limited

500

Internal Error

503

Provider Unavailable

---

# Idempotency

Required for

Publishing

Export

Workflow creation

AI generation

Import

Clients may send

Idempotency-Key

Header.

---

# Rate Limits

Configurable.

Example

100 requests/minute

per authenticated user.

---

# Observability

Every request records

Latency

Status

User

Provider

Workflow

Token usage

Correlation ID

IP

Version

---

# Security

Validate

Authentication

Authorization

Payload

Ownership

Organization isolation

Prompt injection attempts

Input size

---

# Deprecation Policy

Deprecated APIs remain available for one major version.

Responses include

Deprecation

Sunset

Replacement

Headers.

---

# Future APIs

Contest Engine

Code Execution

Leaderboard

Realtime Collaboration

Interview Simulation

Recommendation Engine

Plugin Marketplace

GraphQL Gateway

WebSocket Events

---

# Final Principle

The API is the platform contract.

Frontend implementations may change.

Backend implementations may change.

AI providers may change.

The API contract should remain stable, predictable, versioned, and backward compatible whenever possible.

End of API_SPECIFICATION.md