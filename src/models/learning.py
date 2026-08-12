"""Educational objective: Learning Outcome."""

from __future__ import annotations

from pydantic import Field

from src.core.base import BaseEntity
from src.core.constants import BloomLevel, EntityStatus


class LearningOutcome(BaseEntity):
    """An educational objective tied to an assessment blueprint."""

    description: str = Field(..., min_length=1)
    bloom_level: BloomLevel = BloomLevel.UNDERSTAND
    status: EntityStatus = EntityStatus.ACTIVE


class DifficultyProfile(BaseEntity):
    """Expected challenge level of an assessment."""

    overall_difficulty: str = Field(...)
    estimated_solve_time_minutes: int | None = Field(default=None, ge=0)
    prerequisite_knowledge: list[str] = Field(default_factory=list)
    status: EntityStatus = EntityStatus.ACTIVE
