"""Export job: transformation of a validated assessment into an external format."""

from __future__ import annotations

from datetime import datetime

from pydantic import Field

from src.core.base import BaseEntity
from src.core.constants import EntityStatus, ExportFormat, ExportStatus


class ExportJob(BaseEntity):
    """Represents transformation of an assessment into an external format."""

    assessment_id: int | None = None
    format: ExportFormat = ExportFormat.PLATFORM_JSON
    status: ExportStatus = ExportStatus.PENDING
    output_path: str | None = None
    checksum: str | None = None
    exported_at: datetime | None = None
    entity_status: EntityStatus = Field(default=EntityStatus.ACTIVE, alias="status")
