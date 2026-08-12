"""Prompt: reusable AI instruction, versioned."""

from __future__ import annotations

from pydantic import Field

from src.core.base import BaseEntity
from src.core.constants import PromptStatus


class PromptVersion(BaseEntity):
    """Immutable snapshot of a prompt version."""

    version_number: int = Field(default=1, ge=1)
    changes: str = ""
    approval: bool = False
    evaluation_score: float | None = Field(default=None, ge=0.0, le=100.0)


class Prompt(BaseEntity):
    """A reusable AI instruction treated as version-controlled source."""

    name: str = Field(..., min_length=1)
    owner: str | None = None
    purpose: str = ""
    system_prompt: str = Field(...)
    developer_prompt: str = ""
    prompt_text: str = ""
    input_schema: dict = Field(default_factory=dict)
    output_schema: dict = Field(default_factory=dict)
    status: PromptStatus = PromptStatus.DRAFT
    approved: bool = False
    evaluation_score: float | None = Field(default=None, ge=0.0, le=100.0)
    versions: list[PromptVersion] = Field(default_factory=list)
