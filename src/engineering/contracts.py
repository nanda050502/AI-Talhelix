"""V2 engineering contracts (additive to ``generators/contracts.py``).

These models describe the working artifacts produced and consumed by the
engineering stages of the Assessment Engineering Platform. They mirror the
V2 product redesign: acquisition modes, engineering traceability, reference
solutions, hidden/stress tests, and the final assessment package.

The v1 export schema (``src/validators/schema.py``) is left untouched; every
artifact defined here is carried alongside the platform-compatible JSON.
"""

# ruff: noqa: N815  (camelCase fields intentionally mirror the V2 JSON schema)

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, Field

AcquisitionMode = Literal["search", "original", "hybrid"]


class AcquisitionInsights(BaseModel):
    """Engineering insights extracted from trusted repositories (search mode).

    The purpose of searching is understanding, not copying. These insights
    ground an original assessment in the underlying algorithmic concept.
    """

    algorithm: str = ""
    difficulty: str = ""
    constraints: list[str] = Field(default_factory=list)
    complexity: str = ""
    edgeCases: list[str] = Field(default_factory=list)
    evaluationObjectives: list[str] = Field(default_factory=list)
    inspiration: str = ""


class AcquisitionRecord(BaseModel):
    """Trace of how a question was acquired (search/original/hybrid)."""

    mode: AcquisitionMode = "hybrid"
    sourceRefs: list[str] = Field(default_factory=list)
    insights: AcquisitionInsights = Field(default_factory=AcquisitionInsights)
    rationale: str = ""


class ReferenceSolutionSpec(BaseModel):
    """Official reference solution for a question (source of truth)."""

    language: str = "python"
    code: str = ""
    algorithm: str = ""
    complexity: str = ""
    verified: bool = False


class ComplexitySpec(BaseModel):
    """Complexity analysis for a question."""

    timeBest: str = ""
    timeAverage: str = ""
    timeWorst: str = ""
    space: str = ""
    reasoning: str = ""


class HiddenTestSpec(BaseModel):
    """A hidden test case with its engineering category."""

    category: str = ""
    input: str = ""
    expectedOutput: str = ""
    explanation: str = ""


class StressTestReport(BaseModel):
    """Result of randomized stress testing against the reference solution."""

    rounds: int = 0
    passed: int = 0
    failed: int = 0
    maxInputSize: int = 0
    notes: list[str] = Field(default_factory=list)
    passed_all: bool = False


class StageTrace(BaseModel):
    """Observability record for a single engineering stage."""

    name: str
    provider: str = ""
    model: str = ""
    promptVersion: str = ""
    status: str = "PENDING"
    durationMs: int = 0
    artifacts: list[str] = Field(default_factory=list)


class EngineeringTraceability(BaseModel):
    """Which acquisition mode and review stages were used for a question."""

    acquisitionMode: str = "hybrid"
    stages: list[StageTrace] = Field(default_factory=list)
    startedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    completedAt: datetime | None = None


class QualityScore(BaseModel):
    """Multi-category quality score for a packaged assessment."""

    overall: float = 0.0
    categories: dict[str, float] = Field(default_factory=dict)


class ValidationReport(BaseModel):
    """Structured validation report accompanying the package."""

    status: str = "PENDING"
    overallScore: float = 0.0
    criticalErrors: list[str] = Field(default_factory=list)
    majorErrors: list[str] = Field(default_factory=list)
    minorSuggestions: list[str] = Field(default_factory=list)


class EngineeringPackage(BaseModel):
    """Complete deliverable of the engineering pipeline.

    The final output is not simply an assessment JSON: it is a complete
    assessment package containing every artifact produced and verified by
    the engineering lifecycle.
    """

    assessment: dict[str, Any] = Field(default_factory=dict)
    acquisitionRecords: list[AcquisitionRecord] = Field(default_factory=list)
    referenceSolutions: list[ReferenceSolutionSpec] = Field(default_factory=list)
    complexityAnalysis: list[ComplexitySpec] = Field(default_factory=list)
    sampleTestCases: list[list[HiddenTestSpec]] = Field(default_factory=list)
    hiddenTestCases: list[list[HiddenTestSpec]] = Field(default_factory=list)
    stressTestReports: list[StressTestReport] = Field(default_factory=list)
    validationReports: list[ValidationReport] = Field(default_factory=list)
    qualityScores: list[QualityScore] = Field(default_factory=list)
    traceability: EngineeringTraceability = Field(default_factory=EngineeringTraceability)
