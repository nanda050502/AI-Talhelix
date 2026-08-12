"""Test Case: executable input/output validation for a question."""

from __future__ import annotations

from pydantic import Field

from src.core.base import BaseEntity
from src.core.constants import (
    EntityStatus,
    TestCaseCategory,
    TestCaseVisibility,
)


class TestCase(BaseEntity):
    """Represents executable input/output validation for a question."""

    input: str = Field(..., min_length=0)
    expected_output: str = Field(..., min_length=1)
    explanation: str = ""
    weight: float = Field(default=1.0, ge=0.0)
    visibility: TestCaseVisibility = TestCaseVisibility.HIDDEN
    category: TestCaseCategory = TestCaseCategory.HIDDEN
    order: int = Field(default=0, ge=0)
    tags: list[str] = Field(default_factory=list)
    is_sample: bool = False
    seed: int | None = None
    question_id: int | None = None
    status: EntityStatus = EntityStatus.DRAFT
