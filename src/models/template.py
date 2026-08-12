"""Template: reusable generation blueprint."""

from __future__ import annotations

from pydantic import Field

from src.core.base import BaseEntity
from src.core.constants import EntityStatus


class Template(BaseEntity):
    """A reusable generation blueprint (e.g. Intern Assessment, Array Assessment)."""

    title: str = Field(..., min_length=1)
    category: str = ""
    description: str = ""
    status: EntityStatus = EntityStatus.ACTIVE
