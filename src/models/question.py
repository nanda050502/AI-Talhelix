"""Question, its constraints, starter code, and reference solutions."""

from __future__ import annotations

from pydantic import Field

from src.core.base import BaseEntity
from src.core.constants import (
    AlgorithmCategory,
    Complexity,
    EntityStatus,
    Language,
    QuestionDifficulty,
)
from src.models.testcase import TestCase


class Constraint(BaseEntity):
    """Valid input boundaries for a question (e.g. 1 <= N <= 100000)."""

    type: str = Field(...)
    expression: str = Field(..., min_length=1)
    description: str = ""


class StarterCode(BaseEntity):
    """Language-specific boilerplate provided to candidates."""

    language: Language = Language.PYTHON
    file_name: str | None = None
    function_signature: str = ""
    imports: str = ""
    code: str = Field(..., min_length=1)
    question_id: int | None = None


class ReferenceSolution(BaseEntity):
    """Official implementation used for validation."""

    language: Language = Language.PYTHON
    code: str = Field(..., min_length=1)
    complexity: Complexity | None = None
    explanation: str = ""
    approved: bool = False
    question_id: int | None = None


class Question(BaseEntity):
    """A single programming problem inside an assessment."""

    title: str = Field(..., min_length=1)
    description: str = Field(..., min_length=1)
    difficulty: QuestionDifficulty = QuestionDifficulty.MEDIUM
    marks: float = Field(default=0.0, ge=0.0)
    expected_time_minutes: int | None = Field(default=None, ge=0)
    algorithm_category: AlgorithmCategory = AlgorithmCategory.OTHER
    input_format: str = ""
    output_format: str = ""
    explanation: str = ""
    tags: list[str] = Field(default_factory=list)
    hints: list[str] = Field(default_factory=list)
    order: int = Field(default=0, ge=0)
    assessment_id: int | None = None
    status: EntityStatus = EntityStatus.DRAFT
    constraints: list[Constraint] = Field(default_factory=list)
    test_cases: list[TestCase] = Field(default_factory=list)
    starter_codes: list[StarterCode] = Field(default_factory=list)
    reference_solutions: list[ReferenceSolution] = Field(default_factory=list)
