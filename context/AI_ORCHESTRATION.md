# AI_ORCHESTRATION.md

# Assessment Authoring AI

Version: 1.0

Authoritative AI Orchestration Specification

---

# Purpose

This document defines how artificial intelligence components collaborate to transform a natural language request into a validated, production-ready assessment.

It establishes:

- AI agent responsibilities
- Execution order
- Inputs and outputs
- Retry strategies
- Validation gates
- Provider abstraction
- Context propagation
- Quality assurance
- Human review checkpoints

Every AI workflow implemented in this repository must conform to this specification.

---

# Core Philosophy

The platform does not rely on one monolithic prompt.

Instead, multiple specialized AI agents cooperate through structured contracts.

Each agent performs one responsibility exceptionally well.

No AI agent should attempt to solve the entire problem.

---

# AI Principles

Every AI component must:

Understand before generating.

Plan before writing.

Validate before returning.

Explain important assumptions.

Generate structured outputs.

Never mutate another agent's artifacts.

Respect schema contracts.

Remain deterministic where possible.

---

# AI Execution Pipeline

Natural Language Request

↓

Intent Understanding

↓

Assessment Planning

↓

Blueprint Validation

↓

Metadata Generation

↓

Question Generation

↓

Question Validation

↓

Constraint Generation

↓

Boilerplate Generation

↓

Reference Solution Generation

↓

Sample Test Generation

↓

Hidden Test Generation

↓

Difficulty Estimation

↓

Editorial Generation

↓

Assessment Validation

↓

JSON Export

↓

Human Review

↓

Publish

---

# AI Agents

The system consists of independent agents.

Each agent owns one responsibility.

---

## Agent 01

Intent Understanding Agent

Purpose

Interpret user intent.

Input

Natural language request.

Output

Structured Intent Object.

Responsibilities

Detect assessment type.

Identify audience.

Extract duration.

Infer difficulty.

Identify programming languages.

Infer educational objectives.

Estimate assessment scope.

Never generate assessment content.

---

## Agent 02

Assessment Planner

Purpose

Transform structured intent into an executable blueprint.

Input

Intent Object.

Output

Assessment Blueprint.

Responsibilities

Determine:

Question count

Difficulty distribution

Topic allocation

Marks allocation

Estimated solving time

Learning outcomes

Assessment flow

---

## Agent 03

Metadata Generator

Produces

Assessment title

Description

Instructions

Duration

Passing score

Difficulty profile

Tags

Administrative metadata

No question generation.

---

## Agent 04

Question Generator

Input

Assessment Blueprint.

Produces

Complete question specifications.

Responsibilities

Generate:

Problem statement

Story

Input format

Output format

Constraints

Examples

Difficulty

Expected algorithm

Complexity expectations

---

## Agent 05

Constraint Generator

Purpose

Generate mathematically valid constraints.

Responsibilities

Input limits

Memory limits

Time limits

Edge conditions

Boundary assumptions

Overflow considerations

---

## Agent 06

Boilerplate Generator

Produces

Starter code.

Supported languages

Python

Java

C++

Future

Go

Rust

JavaScript

C#

Kotlin

Requirements

Compilable.

Minimal.

Platform-compatible.

---

## Agent 07

Reference Solution Generator

Produces

Official implementation.

Requirements

Correct.

Efficient.

Readable.

Pass every test case.

---

## Agent 08

Sample Test Generator

Produces

Visible examples.

Requirements

Easy to understand.

Representative.

Consistent with explanation.

---

## Agent 09

Hidden Test Generator

Produces

Validation-only tests.

Categories

Boundary

Corner

Stress

Maximum constraints

Randomized

Regression

Requirements

High coverage.

No duplicates.

---

## Agent 10

Difficulty Analyzer

Responsibilities

Estimate

Difficulty

Knowledge prerequisites

Solve time

Algorithm complexity

Bloom taxonomy

Learning objectives

---

## Agent 11

Editorial Generator

Produces

Explanation.

Algorithm intuition.

Complexity analysis.

Walkthrough.

Common mistakes.

Optimization notes.

---

## Agent 12

Validation Agent

Purpose

Reject incorrect AI outputs.

Checks

Schema validity.

Logic correctness.

Constraint consistency.

Example consistency.

Reference solution.

Compilation.

Duplicate detection.

Export readiness.

The Validation Agent is authoritative.

Generation agents cannot bypass validation.

---

## Agent 13

JSON Export Agent

Transforms validated domain objects into platform-compatible JSON.

Produces

Import-ready assessment package.

---

## Agent 14

Review Assistant

Purpose

Help human reviewers.

Responsibilities

Highlight risks.

Summarize generation.

Show assumptions.

Display validation results.

Recommend improvements.

Never approve automatically.

---

# Context Propagation

Every agent receives:

Current task

Relevant upstream artifacts

Applicable schemas

Relevant prompt versions

Knowledge references

Generation policies

Agents never receive unnecessary context.

---

# Context Object

Every agent receives:

Request ID

Session ID

Organization

User role

Assessment Blueprint

Generation history

Prompt version

Model information

Validation history

Language preferences

Feature flags

---

# AI Contracts

Every agent produces structured output.

Never free-form text.

Example

Planner

↓

Blueprint

Question Generator

↓

Question Object

Boilerplate Generator

↓

StarterCode Object

Validation

↓

Validation Report

Export

↓

Assessment JSON

---

# Retry Strategy

Failures occur at artifact level.

Never restart the entire workflow.

Retry hierarchy

Assessment

↓

Question

↓

Artifact

↓

Validation

↓

Export

Maximum retries configurable.

Escalate persistent failures to human review.

---

# Multi-Provider Strategy

The orchestration layer supports multiple LLM providers.

Provider Interface

generate()

stream()

validate()

embed()

health()

Supported providers

OpenAI

Anthropic

Google

Groq

OpenRouter

Azure OpenAI

Local Models

Provider switching requires no application changes.

---

# Model Selection

Different agents may use different models.

Examples

Planner

Large reasoning model.

Boilerplate

Fast coding model.

Metadata

Small inexpensive model.

Validation

Reasoning-focused model.

Editorial

Creative model.

Model routing should optimize quality and cost.

---

# Prompt Management

Every prompt has:

Unique identifier

Version

Owner

Purpose

Input schema

Output schema

Evaluation score

Approval status

Prompt changes require version increments.

---

# Knowledge Retrieval

Agents may retrieve information from:

Algorithm library

Language guides

Difficulty taxonomy

Templates

Best practices

Educational standards

Knowledge is read-only during generation.

---

# Validation Gates

Mandatory validation after:

Planning

Question generation

Boilerplate generation

Reference solutions

Test generation

Difficulty estimation

JSON export

No downstream stage executes if validation fails.

---

# Human Checkpoints

Human review occurs after:

Assessment generation

Validation

JSON export

AI never publishes automatically.

---

# Observability

Track:

Execution time

Provider

Model

Prompt version

Token usage

Retries

Failures

Validation score

Latency

Cost estimation

---

# Security

Prevent:

Prompt injection

Unsafe code generation

Sensitive information leakage

Schema manipulation

Unauthorized exports

Model misuse

All AI interactions must be logged.

---

# Extensibility

Adding a new AI capability requires:

New agent

New prompt

Input contract

Output contract

Validation rules

Optional UI integration

Existing agents remain unchanged.

---

# Final Principle

AI orchestration is a pipeline of specialized collaborators, not a single intelligent component.

Every agent has one responsibility.

Every artifact is validated.

Every prompt is versioned.

Every decision is traceable.

The orchestration layer exists to maximize quality, maintainability, explainability, and scalability.

End of AI_ORCHESTRATION.md