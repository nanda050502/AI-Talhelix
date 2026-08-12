"""Generation sessions, AI workflows, and executions."""

from __future__ import annotations

from datetime import datetime

from pydantic import Field

from src.core.base import BaseEntity, TokenUsage
from src.core.constants import GenerationStatus, ProviderName


class GenerationSession(BaseEntity):
    """Represents one AI generation workflow execution."""

    session_id: str = Field(...)
    started_at: datetime = Field(...)
    completed_at: datetime | None = None
    provider: ProviderName | None = None
    model: str | None = None
    token_usage: TokenUsage | None = None
    latency_ms: int | None = Field(default=None, ge=0)
    status: GenerationStatus = GenerationStatus.PENDING
    retry_count: int = Field(default=0, ge=0)


class AIWorkflow(BaseEntity):
    """Persistent representation of a generation workflow."""

    workflow_type: str = Field(...)
    current_stage: str = ""
    provider: ProviderName | None = None
    model: str | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    retry_count: int = Field(default=0, ge=0)
    execution_log: list[dict] = Field(default_factory=list)


class AIExecution(BaseEntity):
    """A single model invocation within a workflow."""

    workflow_id: int | None = None
    provider: ProviderName | None = None
    model: str | None = None
    tokens_input: int = Field(default=0, ge=0)
    tokens_output: int = Field(default=0, ge=0)
    latency_ms: int | None = Field(default=None, ge=0)
    cost_estimate: float | None = Field(default=None, ge=0)
    response: str = ""
    status: GenerationStatus = GenerationStatus.PENDING
