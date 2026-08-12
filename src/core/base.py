"""Core shared primitives for every domain entity."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


def utcnow() -> datetime:
    """Return the current UTC timestamp (naive UTC for storage portability)."""
    return datetime.now(timezone.utc)


class BaseEntity(BaseModel):
    """Base class providing the global fields shared by all persisted entities.

    Every entity carries an identifier, audit timestamps, ownership, optimistic
    versioning, a lifecycle status, soft-delete markers, and extensible metadata
    as defined in ``context/DATABASE_ARCHITECTURE.md``.
    """

    model_config = ConfigDict(populate_by_name=True, validate_assignment=True)

    id: int | None = Field(default=None, description="Surrogate primary key.")
    uuid: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="Universally unique public identifier.",
    )
    created_at: datetime = Field(default_factory=utcnow, description="Creation timestamp.")
    updated_at: datetime = Field(default_factory=utcnow, description="Last modification timestamp.")
    created_by: str | None = Field(default=None, description="Actor that created the record.")
    updated_by: str | None = Field(default=None, description="Actor that last modified the record.")
    organization_id: str | None = Field(default=None, description="Owning tenant identifier.")
    version: int = Field(default=1, ge=1, description="Optimistic concurrency version.")
    deleted: bool = Field(default=False, description="Soft-delete flag.")
    deleted_at: datetime | None = Field(default=None, description="Soft-delete timestamp.")
    deleted_by: str | None = Field(default=None, description="Actor that soft-deleted the record.")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Extensible metadata.")


class TokenUsage(BaseModel):
    """Token and cost accounting for a single model invocation."""

    input_tokens: int = Field(default=0, ge=0)
    output_tokens: int = Field(default=0, ge=0)
    total_tokens: int = Field(default=0, ge=0)
    cost_estimate: float | None = Field(default=None, ge=0)
