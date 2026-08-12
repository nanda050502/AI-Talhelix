"""Assessment Blueprint: a structured plan produced before content generation."""

from __future__ import annotations

from pydantic import Field

from src.core.base import BaseEntity
from src.core.constants import EntityStatus, Language
from src.models.learning import LearningOutcome
from src.models.organization import Topic
from src.models.question import Constraint


class AssessmentBlueprint(BaseEntity):
    """A plan describing what should be created, before content is generated."""

    target_audience: str | None = None
    duration_minutes: int | None = Field(default=None, gt=0)
    difficulty_distribution: dict[str, int] = Field(
        default_factory=dict, description="Difficulty level -> question count."
    )
    language_support: list[Language] = Field(default_factory=list)
    topics: list[Topic] = Field(default_factory=list)
    marks_distribution: dict[str, float] = Field(
        default_factory=dict, description="Topic/difficulty -> allocated marks."
    )
    estimated_question_count: int = Field(default=0, ge=0)
    learning_objectives: list[LearningOutcome] = Field(default_factory=list)
    constraints: list[Constraint] = Field(default_factory=list)
    status: EntityStatus = EntityStatus.DRAFT
