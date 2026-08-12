"""Content-bearing entity: Assessment and its Blueprint."""

from __future__ import annotations

from pydantic import Field, field_validator

from src.core.base import BaseEntity
from src.core.constants import (
    AssessmentType,
    DifficultyLevel,
    EntityStatus,
    Visibility,
)
from src.models.blueprint import AssessmentBlueprint
from src.models.question import Question


class Assessment(BaseEntity):
    """The highest-level artifact: a complete coding evaluation.

    Contains metadata, scoring rules, and a collection of questions.
    """

    title: str = Field(..., min_length=1, max_length=150)
    description: str = Field(default="", max_length=2000)
    duration_minutes: int = Field(..., gt=0)
    passing_score: float = Field(default=0.0, ge=0.0, le=100.0)
    total_marks: float = Field(default=0.0, ge=0.0)
    difficulty_profile: DifficultyLevel = DifficultyLevel.MIXED
    assessment_type: AssessmentType = AssessmentType.CODING
    instructions: list[str] = Field(default_factory=list)
    visibility: Visibility = Visibility.PRIVATE
    status: EntityStatus = EntityStatus.DRAFT
    published_version: int | None = None
    draft_version: int | None = None
    blueprint: AssessmentBlueprint | None = None
    questions: list[Question] = Field(default_factory=list)

    @field_validator("passing_score")
    @classmethod
    def _validate_passing_score(cls, value: float) -> float:
        if value != 0.0 and not (0 < value <= 100):
            raise ValueError("passing_score must be between 0 and 100")
        return value
