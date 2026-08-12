"""Supporting domain entities: Organization, User, Topic, Learning Outcome."""

from __future__ import annotations

from typing import Any

from pydantic import Field

from src.core.base import BaseEntity
from src.core.constants import EntityStatus, OrganizationType, SubscriptionPlan, UserRole


class Organization(BaseEntity):
    """Top-level tenant that owns users, assessments, and prompts."""

    name: str = Field(..., min_length=1)
    slug: str = Field(..., min_length=1)
    logo: str | None = None
    timezone: str = Field(default="UTC")
    type: OrganizationType = OrganizationType.BOOTCAMP
    plan: SubscriptionPlan = SubscriptionPlan.FREE
    settings: dict[str, Any] = Field(default_factory=dict)
    status: EntityStatus = EntityStatus.ACTIVE


class User(BaseEntity):
    """A platform actor that creates, reviews, and publishes content."""

    name: str = Field(..., min_length=1)
    email: str = Field(...)
    role: UserRole = UserRole.AUTHOR
    avatar: str | None = None
    preferences: dict[str, Any] = Field(default_factory=dict)
    status: EntityStatus = EntityStatus.ACTIVE


class Topic(BaseEntity):
    """A conceptual subject (e.g. Arrays, Graphs, Dynamic Programming)."""

    name: str = Field(..., min_length=1)
    parent_topic: str | None = None
    difficulty_weight: float = Field(default=0.0, ge=0.0)
    description: str = ""
