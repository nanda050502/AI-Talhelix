# SYSTEM_ARCHITECTURE.md

# Assessment Authoring AI

Version: 1.0

Authoritative System Architecture Specification

---

# Purpose

This document defines the complete logical architecture of the Assessment Authoring AI platform.

It specifies:

- System boundaries
- Core modules
- Internal services
- AI orchestration
- Data flow
- Storage strategy
- Validation pipeline
- Export pipeline
- Extension model

Implementation details may evolve, but this architecture is considered the canonical reference.

---

# Architectural Principles

The system is built around the following principles:

- AI-first
- Modular
- Stateless services where possible
- Structured data contracts
- Independent generators
- Validation before persistence
- Deterministic exports
- Replaceable AI providers
- Extensible module boundaries

---

# High-Level Architecture

```
                User
                  │
                  ▼
         AI Conversation Layer
                  │
                  ▼
        Assessment Planner Service
                  │
      ┌───────────┼────────────┐
      ▼           ▼            ▼
 Question     Metadata      Assessment
 Generator    Generator      Planner
      │           │            │
      └──────┬────┴──────┬─────┘
             ▼
     Artifact Generation Pipeline
             │
 ┌───────────┼─────────────────────┐
 ▼           ▼                     ▼
 Boilerplate Test Case      Reference Solution
 Generator    Generator      Generator
 │             │                    │
 └─────────────┴────────────┬───────┘
                            ▼
                  Validation Engine
                            │
             ┌──────────────┼──────────────┐
             ▼              ▼              ▼
     Schema Validation  Logic Validation  Solution Validation
                            │
                            ▼
                  Difficulty Analyzer
                            │
                            ▼
                  JSON Export Engine
                            │
                            ▼
                     Admin Review UI
                            │
                            ▼
                         Publish
```

---

# Layered Architecture

Layer 1

Presentation

Responsibilities

- Chat interface
- Wizard interface
- Assessment editor
- Review dashboard
- Validation viewer

---

Layer 2

Application Layer

Responsibilities

- Request orchestration
- Workflow execution
- Session management
- Prompt routing

---

Layer 3

AI Services

Contains every generation module.

Planner

Question Generator

Constraint Generator

Boilerplate Generator

Solution Generator

Editorial Generator

Test Generator

Difficulty Estimator

Metadata Generator

Hint Generator

---

Layer 4

Validation

Schema Validator

Example Validator

Reference Solution Validator

Compilation Validator

Constraint Validator

Duplicate Detector

Difficulty Validator

JSON Validator

---

Layer 5

Persistence

Assessment Storage

Prompt Library

Templates

Knowledge Base

Version History

Audit Logs

---

Layer 6

Infrastructure

Authentication

Caching

Queue

Storage

Monitoring

Provider Management

---

# Core Services

## 1 Assessment Planner

Input

Natural language request

Output

Assessment Blueprint

Responsibilities

Interpret intent.

Extract topics.

Determine duration.

Estimate number of questions.

Assign marks.

Estimate difficulty distribution.

Produce generation plan.

---

## 2 Metadata Generator

Produces

Title

Description

Duration

Passing Score

Difficulty Mix

Tags

Assessment Settings

No coding logic exists here.

---

## 3 Question Generator

Consumes

Assessment Blueprint

Produces

Question Specifications

Responsibilities

Generate

Problem statement

Examples

Constraints

Input format

Output format

Difficulty

Tags

Expected algorithms

---

## 4 Boilerplate Generator

Produces starter code.

Supported Languages

Python

Java

C++

Future

JavaScript

Go

Rust

Kotlin

C#

---

Responsibilities

Correct function signatures

Correct main functions

Platform compatibility

Compilation readiness

---

## 5 Test Case Generator

Produces

Visible samples

Hidden tests

Boundary cases

Stress tests

Corner cases

Randomized validation cases

Responsibilities

Maximize coverage.

Avoid duplicates.

Maintain determinism.

---

## 6 Reference Solution Generator

Produces

Official solution

Every supported language.

Requirements

Efficient

Readable

Correct

Pass all generated tests

---

## 7 Validation Engine

Responsible for verifying every artifact.

Submodules

Schema Validator

Problem Validator

Solution Validator

Compilation Validator

JSON Validator

Example Validator

Duplicate Validator

Difficulty Validator

Validation must execute before export.

---

## 8 Difficulty Analyzer

Determines

Difficulty

Estimated solve time

Knowledge prerequisites

Algorithm category

Bloom's taxonomy

Learning outcome mapping

---

## 9 JSON Export Engine

Transforms internal objects into platform JSON.

Responsibilities

Schema compliance

Formatting

Ordering

Normalization

Pretty formatting

Deterministic output

---

# Data Contracts

Every module communicates through structured contracts.

Never raw text.

Example

Planner Output

↓

Question Input

↓

Question Output

↓

Boilerplate Input

↓

Boilerplate Output

↓

Validation Input

↓

Export Output

Each contract must be versioned.

---

# AI Provider Layer

The platform must not depend on a single LLM.

Supported abstraction

```
AIProvider

generate()

stream()

embed()

validate()

health()
```

Possible Providers

OpenAI

Anthropic

Google

Groq

OpenRouter

Local Models

Provider switching must require zero architectural changes.

---

# Prompt Library

Prompts are treated as source code.

Every prompt has

Unique ID

Version

Owner

Purpose

Input schema

Output schema

Evaluation history

Change log

Prompts are stored independently from application logic.

---

# Knowledge Base

Stores reusable information.

Examples

Algorithm taxonomy

Programming concepts

Difficulty guidelines

Assessment templates

Language templates

Coding standards

Validation rules

Educational objectives

---

# Storage Model

Logical collections

Assessments

Questions

Templates

Prompt Versions

Exports

Generation Sessions

Validation Reports

Audit Logs

Organizations

Users

---

# Event Flow

User Request

↓

Planner Complete

↓

Metadata Generated

↓

Questions Generated

↓

Boilerplates Generated

↓

Solutions Generated

↓

Tests Generated

↓

Validation Complete

↓

Difficulty Assigned

↓

JSON Exported

↓

Human Review

↓

Publish

Every stage emits events for monitoring.

---

# Failure Recovery

Every generation stage must support retry.

Failures should never restart the entire workflow.

Retry granularity

Assessment

Question

Artifact

Validation

Export

---

# Observability

Record

Generation duration

Provider used

Token usage

Retry count

Validation failures

Compilation failures

Export failures

Prompt versions

System latency

---

# Security

Never execute generated code without sandboxing.

Validate imports.

Validate file size.

Validate recursion limits.

Prevent prompt injection.

Sanitize generated content.

Protect API keys.

Maintain audit logs.

---

# Extensibility

Adding a new assessment type should involve:

New planner template

New generator

New validator

Optional exporter

Existing modules should remain unchanged.

---

# Final Principle

Every module owns exactly one responsibility.

Modules communicate through structured contracts.

Validation is mandatory.

Prompts are versioned.

AI providers are replaceable.

Architecture must remain understandable, testable, and extensible as the platform grows.

End of SYSTEM_ARCHITECTURE.md