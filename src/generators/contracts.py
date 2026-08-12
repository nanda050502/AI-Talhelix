"""Structured contracts exchanged between pipeline stages.

These models define the working artifacts produced and consumed by AI agents.
They are separate from the persistence domain models in ``src/models`` and
mirror the JSON schemas declared in the prompt library.
"""

# ruff: noqa: N815  (camelCase fields intentionally mirror the JSON schema)

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class IntentObject(BaseModel):
    """Canonical, normalized interpretation of a user request (PROMPT-002)."""

    purpose: str = ""
    company: str | None = None
    assessmentTitle: str = "Unknown"
    assessmentType: str = "Coding"
    audience: str = ""
    difficulty: str = "Unknown"
    languages: list[str] = Field(default_factory=list)
    topics: list[str] = Field(default_factory=list)
    learningObjectives: list[str] = Field(default_factory=list)
    questionCount: int = Field(default=0, ge=0)
    durationMinutes: int = Field(default=0, ge=0)
    constraints: dict[str, Any] = Field(default_factory=dict)
    tags: list[str] = Field(default_factory=list)
    missingInformation: list[str] = Field(default_factory=list)


class IntentValidation(BaseModel):
    """Result of validating a normalized intent (PROMPT-003)."""

    status: str = "PENDING"
    score: int = Field(default=0, ge=0, le=100)
    errors: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
    readyForPlanning: bool = False


class QuestionPlan(BaseModel):
    """Blueprint entry for a single question (PROMPT-004)."""

    questionId: str = ""
    purpose: str = ""
    difficulty: str = ""
    primaryTopic: str = ""
    secondaryTopics: list[str] = Field(default_factory=list)
    learningObjective: str = ""
    estimatedSolveTime: int = 10
    marks: float = 0.0
    expectedComplexity: str = ""
    generatorNotes: str = ""
    validationNotes: str = ""


class AssessmentBlueprint(BaseModel):
    """Structured plan produced before content generation (PROMPT-004)."""

    assessment: dict[str, Any] = Field(default_factory=dict)
    sections: list[dict[str, Any]] = Field(default_factory=list)
    questionPlan: list[QuestionPlan] = Field(default_factory=list)
    timePlan: dict[str, Any] = Field(default_factory=dict)
    difficultyPlan: dict[str, Any] = Field(default_factory=dict)
    evaluationPlan: dict[str, Any] = Field(default_factory=dict)
    generationDirectives: list[str] = Field(default_factory=list)


class ExampleCase(BaseModel):
    """A visible example for a question (PROMPT-008/012)."""

    input: str
    output: str
    explanation: str = ""


class QuestionSpec(BaseModel):
    """Complete specification for a single question (PROMPT-008)."""

    questionTitle: str = ""
    difficulty: str = "Medium"
    marks: float = 0.0
    tags: list[str] = Field(default_factory=list)
    description: str = ""
    problemStatement: str = ""
    inputFormat: str = ""
    outputFormat: str = ""
    constraints: list[str] = Field(default_factory=list)
    examples: list[ExampleCase] = Field(default_factory=list)
    explanation: str = ""
    starterCodeReference: str = ""
    expectedFunctionSignature: str = ""
    metadata: dict[str, Any] = Field(default_factory=dict)


class StarterCodeSpec(BaseModel):
    """Starter code snippet for a language (STARTER_CODE_GENERATOR)."""

    language: str = ""
    code: str = ""


class TestCaseSpec(BaseModel):
    """A test case definition (TESTCASE/HIDDEN_TEST)."""

    input: str = ""
    expectedOutput: str = ""
    explanation: str = ""
    isSample: bool = False
    orderIndex: int = 0
    weight: int = 1


class AssessmentPackage(BaseModel):
    """Final assembled assessment prior to JSON export."""

    assessment_title: str = ""
    assessment_description: str = ""
    duration_minutes: int = Field(default=0, ge=0)
    passing_score: int = Field(default=0, ge=0, le=100)
    seb_enabled: bool = False
    questions: list[dict[str, Any]] = Field(default_factory=list)
