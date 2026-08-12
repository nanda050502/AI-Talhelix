"""Validation report and errors."""

from __future__ import annotations

from datetime import datetime

from pydantic import Field

from src.core.base import BaseEntity
from src.core.constants import EntityStatus, Severity, ValidationStatus


class ValidationError(BaseEntity):
    """A single validation finding attached to a report."""

    error_code: str = Field(..., min_length=1)
    severity: Severity = Severity.ERROR
    message: str = Field(..., min_length=1)
    location: str | None = None
    recommendation: str | None = None


class ValidationReport(BaseEntity):
    """Outcome of automated quality checks for an assessment."""

    assessment_id: int | None = None
    overall_status: ValidationStatus = ValidationStatus.PENDING
    schema_status: ValidationStatus = ValidationStatus.PENDING
    compilation_status: ValidationStatus = ValidationStatus.PENDING
    logic_status: ValidationStatus = ValidationStatus.PENDING
    difficulty_status: ValidationStatus = ValidationStatus.PENDING
    duplicate_status: ValidationStatus = ValidationStatus.PENDING
    export_status: ValidationStatus = ValidationStatus.PENDING
    score: float = Field(default=0.0, ge=0.0, le=100.0)
    errors: list[ValidationError] = Field(default_factory=list)
    warnings: list[ValidationError] = Field(default_factory=list)
    generated_at: datetime | None = None
    status: EntityStatus = EntityStatus.ACTIVE
