"""Review: human review before publication."""

from __future__ import annotations

from datetime import datetime

from pydantic import Field

from src.core.base import BaseEntity
from src.core.constants import ReviewStatus


class Review(BaseEntity):
    """Represents human review of an assessment before publication."""

    assessment_id: int | None = None
    reviewer: str = Field(..., min_length=1)
    status: ReviewStatus = ReviewStatus.PENDING
    comments: str = ""
    approved_at: datetime | None = None
