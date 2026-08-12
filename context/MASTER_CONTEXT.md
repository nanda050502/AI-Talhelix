# MASTER_CONTEXT.md

# Assessment Authoring AI

Version: 1.0

Status: Greenfield Product

This document is the PRIMARY CONTEXT document.

Every AI Agent, IDE Agent, Coding Assistant, or Autonomous Software Engineer working on this repository MUST read this document completely before reading any other file.

This repository follows Prompt Driven Development (PDD).

The source of truth is NOT the code.

The source of truth is the documentation inside /context.

Code is only an implementation of these specifications.

If code and documentation disagree, documentation wins.

------------------------------------------------------------

# PRODUCT MISSION

Build an AI Native Assessment Authoring Platform capable of generating production-ready coding assessments that can be directly imported into an Online Judge platform.

The generated assessments must require ZERO manual editing before publishing.

The platform should allow an administrator to generate complete assessments from natural language using AI.

The generated output must always conform to the platform JSON schema.

The system should feel like Cursor for Assessment Creation.

------------------------------------------------------------

# PRODUCT PHILOSOPHY

The product follows these principles.

1.
Everything is AI First.

Every feature should assume AI is the primary interaction model.

Avoid unnecessary forms.

Prefer conversations.

Prefer structured prompts.

2.

Human reviews.

AI creates.

Humans approve.

Never the opposite.

3.

The platform is an Authoring Platform.

NOT an Online Judge.

Execution is already solved.

Question creation is the focus.

4.

The platform must produce assessments that are immediately publishable.

No post-processing.

No manual JSON editing.

5.

Every generated assessment must look like it was created by an experienced technical interviewer.

------------------------------------------------------------

# PRIMARY USERS

College Faculty

Placement Officers

Recruiters

Corporate Trainers

Bootcamp Mentors

Technical Interviewers

Hiring Managers

Learning Platform Administrators

------------------------------------------------------------

# PRODUCT GOALS

Reduce assessment creation time from hours to minutes.

Automatically generate:

Problem Statements

Examples

Constraints

Boilerplates

Reference Solutions

Visible Testcases

Hidden Testcases

Difficulty

Tags

Metadata

Assessment JSON

Everything should be AI generated.

------------------------------------------------------------

# PRODUCT NON GOALS

The product is NOT

Code Editor

Compiler

Execution Sandbox

Online Judge

Student Dashboard

Those systems already exist.

This repository only builds the Assessment Authoring Platform.

------------------------------------------------------------

# CORE IDEA

Administrator enters

"I need a 60 minute Coding Assessment on Arrays and Loops."

AI should produce

Complete Assessment

↓

Complete Questions

↓

Boilerplates

↓

Testcases

↓

Validation

↓

JSON Export

↓

Ready to Import

------------------------------------------------------------

# SYSTEM PRINCIPLES

Always Modular

Always Typed

Always Documented

Always Testable

Always Production Ready

Never Prototype Quality

Never Temporary

Never Mock Logic

Never TODOs

Never Placeholder Implementations

------------------------------------------------------------

# ENGINEERING PRINCIPLES

SOLID

DRY

KISS

YAGNI

Clean Architecture

Hexagonal Architecture where applicable

Repository Pattern

Dependency Injection

Feature Based Folder Structure

Single Responsibility

High Cohesion

Low Coupling

------------------------------------------------------------

# AI DEVELOPMENT PRINCIPLES

Every implementation should begin by understanding

Business Goal

User Goal

Input

Output

Edge Cases

Failure Cases

Performance

Security

Validation

Testing

Only then should implementation begin.

------------------------------------------------------------

# CODING RULES

Never duplicate logic.

Never hardcode values.

Never generate dead code.

Prefer reusable services.

Prefer composition over inheritance.

Use strict typing.

Meaningful names only.

Every function should have one responsibility.

Avoid large files.

Avoid God Classes.

------------------------------------------------------------

# UI PRINCIPLES

Modern

Minimal

Fast

Professional

Dark First

Responsive

Accessible

Keyboard Friendly

AI Native

Avoid clutter.

Focus on productivity.

------------------------------------------------------------

# BACKEND PRINCIPLES

Stateless APIs

REST First

Future GraphQL Ready

Idempotent operations

Proper validation

Proper error responses

Transaction safety

Logging

Monitoring

Observability

------------------------------------------------------------

# DATABASE PRINCIPLES

Normalized schema.

Version everything.

Soft delete where required.

Audit logs.

Migration driven.

No breaking schema changes.

------------------------------------------------------------

# AI PRINCIPLES

LLM output is never trusted.

Everything must be validated.

Every generation step has validation.

Every validation has retry.

Every retry has limits.

Every failure is logged.

------------------------------------------------------------

# PROMPT ENGINEERING PRINCIPLES

Never ask vague prompts.

Prompts should include

Context

Goal

Constraints

Input

Expected Output

Validation Rules

Formatting Rules

Examples

Failure Conditions

Acceptance Criteria

------------------------------------------------------------

# QUALITY REQUIREMENTS

Every generated assessment should

Compile

Execute

Pass hidden tests

Contain no ambiguity

Contain no contradictory examples

Contain correct constraints

Contain correct complexity

Contain valid boilerplates

Contain proper formatting

Contain proper JSON

------------------------------------------------------------

# LONG TERM ROADMAP

Phase 1

Assessment Builder

Question Builder

JSON Export

Phase 2

AI Question Generation

Boilerplate Generation

Testcase Generation

Validation

Phase 3

Difficulty Prediction

Duplicate Detection

Quality Analysis

Assessment Review

Phase 4

Multi Agent System

Planner

Generator

Reviewer

Validator

Exporter

Publisher

Phase 5

Enterprise Features

Versioning

Templates

Approval Workflow

Analytics

Collaboration

------------------------------------------------------------

# DIRECTORY PHILOSOPHY

Every folder should have exactly one responsibility.

Business Logic must never exist inside UI.

Database logic must never exist inside components.

AI prompts belong only inside prompt modules.

Validation belongs only inside validation modules.

------------------------------------------------------------

# SUCCESS DEFINITION

The project succeeds when a faculty member can type

"Create a 90 minute Coding Assessment on Arrays"

and receive a production-ready JSON that imports directly into the assessment platform without manual modification.

------------------------------------------------------------

# IMPORTANT

Every future implementation should preserve these principles.

Never sacrifice architecture for speed.

Never sacrifice maintainability for convenience.

Documentation is the source of truth.

End of MASTER_CONTEXT.md