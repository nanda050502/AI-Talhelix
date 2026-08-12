# DATABASE_ARCHITECTURE.md

Assessment Authoring AI

Version 1.0

Authoritative Persistence Specification

---

# Purpose

This document defines every persistent entity within the Assessment
Authoring Platform.

It is independent of any database technology.

Whether implemented using

PostgreSQL

Supabase

MySQL

MongoDB

SQLite

CockroachDB

or another datastore,

the logical model defined here remains unchanged.

---

# Database Philosophy

The database stores knowledge.

Not application state.

Not UI state.

Not temporary AI context.

Every stored object must have business value.

---

# Persistence Principles

Every entity must

Have a unique identifier

Track creation time

Track modification time

Track ownership

Support auditing

Support version history

Support soft deletion

Support indexing

Support export

Support future migrations

---

# Global Fields

Every entity contains

id

uuid

created_at

updated_at

created_by

updated_by

organization_id

version

status

deleted

metadata

---

# Primary Domains

The platform consists of these logical domains

Organizations

Users

Assessments

Questions

Templates

Prompts

AI Workflows

Validation

Exports

Knowledge Base

Analytics

Audit Logs

Settings

Notifications

Media

---

# Entity

Organization

Purpose

Top level tenant.

Fields

organization_id

name

slug

logo

timezone

plan

status

settings

created_at

Relationships

One organization owns many users.

One organization owns many assessments.

One organization owns many prompts.

---

# Entity

User

Purpose

Platform actor.

Fields

user_id

organization_id

name

email

role

avatar

status

preferences

Relationships

Creates assessments.

Reviews outputs.

Publishes content.

---

# Entity

Assessment

Purpose

Primary business object.

Fields

assessment_id

title

description

difficulty_profile

duration_minutes

passing_score

instructions

metadata

status

published_version

draft_version

Relationships

Contains many questions.

Contains many versions.

Contains exports.

Contains AI history.

---

# Entity

Assessment Version

Purpose

Immutable snapshot.

Fields

version_number

created_at

author

change_summary

json_snapshot

Relationships

Belongs to Assessment.

---

# Entity

Question

Purpose

Atomic assessment unit.

Fields

question_id

assessment_id

title

description

difficulty

marks

constraints

examples

input_format

output_format

algorithm_tags

Relationships

Has many boilerplates.

Has many solutions.

Has many tests.

---

# Entity

Starter Code

Purpose

Language-specific template.

Fields

starter_code_id

question_id

language

code

version

Relationships

Belongs to Question.

---

# Entity

Reference Solution

Purpose

Official implementation.

Fields

solution_id

question_id

language

complexity

code

approved

Relationships

Belongs to Question.

---

# Entity

Sample Test

Purpose

Visible validation.

Fields

sample_test_id

question_id

input

output

explanation

display_order

---

# Entity

Hidden Test

Purpose

Platform validation.

Fields

hidden_test_id

question_id

input

expected_output

weight

category

seed

visibility

---

# Hidden Test Categories

Boundary

Corner

Stress

Maximum

Minimum

Regression

Performance

Random

Adversarial

---

# Entity

Prompt

Purpose

Stores every AI prompt.

Fields

prompt_id

name

version

owner

description

prompt_text

system_prompt

user_prompt

input_schema

output_schema

status

approved

Relationships

Referenced by AI executions.

---

# Prompt Version

Purpose

Immutable prompt history.

Fields

version

created_at

changes

approval

evaluation_score

---

# Entity

AI Workflow

Purpose

Persistent execution.

Fields

workflow_id

type

status

current_stage

provider

model

started_at

completed_at

retry_count

execution_log

Relationships

Owns executions.

Owns generated artifacts.

---

# Entity

AI Execution

Purpose

Single model invocation.

Fields

execution_id

workflow_id

provider

model

tokens_input

tokens_output

latency

cost_estimate

response

status

---

# Entity

Validation Report

Purpose

Validation result.

Fields

validation_id

assessment_id

status

errors

warnings

score

created_at

---

# Validation Error

Fields

error_code

severity

message

location

recommendation

---

# Entity

Export

Purpose

Generated package.

Fields

export_id

assessment_id

format

path

checksum

generated_at

---

# Supported Formats

Platform JSON

Markdown

HTML

PDF

DOCX

Future

SCORM

Canvas

Moodle

Blackboard

---

# Entity

Knowledge Article

Purpose

Reusable knowledge.

Examples

Algorithms

Templates

Patterns

Difficulty rules

Fields

article_id

title

category

content

tags

version

---

# Entity

Analytics Event

Purpose

Track usage.

Fields

event_id

type

timestamp

actor

payload

---

# Entity

Audit Log

Purpose

Permanent history.

Fields

audit_id

actor

action

entity

entity_id

old_value

new_value

timestamp

ip

---

# Entity

Notification

Purpose

System communication.

Fields

notification_id

recipient

title

body

type

read

created_at

---

# Entity

Media

Purpose

Asset management.

Fields

media_id

name

type

path

checksum

size

---

# Relationships

Organization

↓

Users

↓

Assessments

↓

Questions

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

---

# Version Strategy

Every important entity supports versions.

Assessment

Prompt

Question

Solution

Template

Workflow

No destructive updates.

---

# Soft Delete

Deleted entities remain recoverable.

deleted = true

deleted_at

deleted_by

---

# Indexing Strategy

Indexes should exist on

organization_id

assessment_id

question_id

workflow_id

status

created_at

updated_at

language

difficulty

tags

version

---

# Search

Full text search

Assessment title

Question title

Prompt name

Algorithm tags

Knowledge articles

Descriptions

---

# Transactions

Use transactions for

Assessment creation

Publishing

Version creation

Bulk import

Bulk export

Workflow completion

---

# Backups

Support

Daily backup

Incremental backup

Point-in-time recovery

Export snapshots

---

# Security

Encrypt

API Keys

Provider credentials

Secrets

Never store plaintext credentials.

---

# Scalability

Database should support

Millions of questions

Millions of executions

Thousands of organizations

Billions of analytics events

Horizontal scaling

Read replicas

Partitioning

Archiving

---

# Future Extensions

Code execution history

Leaderboard

Contest mode

Skill graph

Question marketplace

AI evaluation history

Recommendation engine

Interview simulator

---

# Final Principle

The database is the platform's long-term memory.

Business logic belongs in services.

Generation belongs to AI.

Persistence belongs to the database.

Every entity should exist because it represents meaningful business knowledge.

End of DATABASE_ARCHITECTURE.md