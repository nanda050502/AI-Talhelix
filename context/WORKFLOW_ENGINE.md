# WORKFLOW_ENGINE.md

# Assessment Authoring AI

Version: 1.0

Authoritative Workflow Specification

Status

Canonical

---

# Purpose

This document defines every workflow supported by the platform.

A workflow represents a business process.

Each workflow is composed of ordered stages.

Each stage owns one responsibility.

Every workflow is resumable.

Every stage is observable.

Every stage is independently retryable.

---

# Workflow Philosophy

The system is workflow-driven.

Everything the platform performs is represented as a workflow.

Examples

Assessment Creation

Question Generation

Assessment Review

Publishing

JSON Export

Template Import

Validation

Prompt Evaluation

Knowledge Synchronization

Version Publishing

Future workflows should reuse the same engine.

---

# Workflow Engine Responsibilities

The engine is responsible for

Executing stages

Maintaining state

Tracking history

Retrying failures

Persisting progress

Resuming interrupted work

Emitting events

Recording metrics

Supporting rollback when possible

---

# Workflow Characteristics

Every workflow must have

Workflow ID

Workflow Type

Current State

Current Stage

Owner

Creation Time

Completion Time

Retry Count

Execution Log

Input Payload

Output Payload

Error History

---

# Workflow Lifecycle

Created

↓

Queued

↓

Running

↓

Waiting

↓

Retrying

↓

Completed

↓

Archived

Possible terminal states

Completed

Cancelled

Failed

Expired

---

# Workflow Types

Assessment Generation

Question Regeneration

Assessment Editing

Validation

Publishing

Export

Import

Review

Template Creation

Prompt Evaluation

Knowledge Indexing

AI Fine-Tuning Dataset Generation

---

# Assessment Generation Workflow

Stage 1

Receive Request

Input

Natural language request

Output

Workflow context

---

Stage 2

Intent Analysis

Owner

Intent Understanding Agent

Output

Intent Object

Validation

Intent completeness

---

Stage 3

Assessment Planning

Owner

Assessment Planner

Output

Assessment Blueprint

Validation

Blueprint validation

---

Stage 4

Metadata Generation

Owner

Metadata Generator

Output

Assessment metadata

---

Stage 5

Question Generation

Owner

Question Generator

Output

Question objects

Parallel Execution

Supported

Each question may be generated independently.

---

Stage 6

Constraint Generation

Owner

Constraint Generator

Parallel

Yes

---

Stage 7

Starter Code Generation

Owner

Boilerplate Generator

Parallel

Yes

Languages execute independently.

---

Stage 8

Reference Solution Generation

Parallel

Yes

Each language is independent.

---

Stage 9

Sample Test Generation

Parallel

Yes

---

Stage 10

Hidden Test Generation

Parallel

Yes

---

Stage 11

Difficulty Analysis

Sequential

---

Stage 12

Editorial Generation

Parallel

Supported

---

Stage 13

Validation

Owner

Validation Engine

Must complete successfully.

---

Stage 14

JSON Export

Produces

Platform JSON

---

Stage 15

Human Review

Owner

Reviewer

---

Stage 16

Publish

Terminal stage

---

# Parallel Execution Model

The workflow engine supports parallel execution where dependencies allow.

Example

```
Question 1

Starter Code

Solutions

Tests

↓

Validation

Question 2

Starter Code

Solutions

Tests

↓

Validation

Question 3

Starter Code

Solutions

Tests

↓

Validation
```

The assessment completes only after all branches succeed.

---

# Retry Policy

Retry levels

Workflow

Question

Artifact

Stage

Default retry

3

Configurable

Yes

Exponential backoff

Supported

---

# Resume Policy

A workflow never restarts from the beginning unless explicitly requested.

Resume occurs from the last successful stage.

Example

Intent ✓

Planning ✓

Metadata ✓

Question Generation ✓

Validation ✗

Resume

↓

Validation

No regeneration required.

---

# State Machine

Allowed transitions

Created

↓

Queued

↓

Running

↓

Waiting

↓

Retrying

↓

Completed

Invalid transitions are rejected.

---

# Event System

Every stage emits events.

Examples

WorkflowCreated

WorkflowStarted

StageStarted

StageCompleted

StageFailed

RetryScheduled

WorkflowCompleted

WorkflowCancelled

ExportCompleted

ReviewApproved

AssessmentPublished

---

# Event Payload

Every event contains

Workflow ID

Stage

Timestamp

Duration

Status

Actor

Provider

Correlation ID

---

# Human Interaction Points

Users may

Pause workflow

Resume workflow

Cancel workflow

Approve outputs

Reject outputs

Request regeneration

Edit outputs

Restart specific stages

---

# Regeneration Workflow

Users may regenerate

Entire assessment

Single question

Single boilerplate

Hidden tests

Metadata

Solutions

Editorial

Regeneration never affects unrelated artifacts.

---

# Validation Workflow

Validation executes automatically.

Checks include

Schema

Compilation

Examples

Constraints

Logic

Complexity

Duplicate detection

JSON compliance

Validation failures create actionable reports.

---

# Export Workflow

Supported exports

Platform JSON

Markdown

PDF

DOCX

HTML

Future

LMS Packages

API Bundles

SCORM

Each export format is an independent plugin.

---

# Review Workflow

States

Pending

In Review

Approved

Rejected

Needs Revision

Only approved assessments can be published.

---

# Metrics

Track

Workflow duration

Stage duration

Retries

Failure rate

Generation quality

Token usage

Cost

Latency

Validation score

User edits

---

# Extensibility

A new workflow must define

Unique workflow type

Stages

State transitions

Input schema

Output schema

Validation policy

Retry policy

Events

Metrics

---

# Final Principle

The workflow engine is the execution backbone of the platform.

Every feature is implemented as a workflow.

Every workflow is observable.

Every workflow is resumable.

Every workflow is independently testable.

The engine should enable reliable, scalable, AI-native assessment generation regardless of future feature growth.

End of WORKFLOW_ENGINE.md