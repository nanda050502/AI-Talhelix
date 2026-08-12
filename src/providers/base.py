"""LLM provider abstractions.

Defines the provider-agnostic interface every LLM backend must implement, and
the structured response/request payloads shared across providers. The interface
follows ``context/AI_ORCHESTRATION.md`` (generate/stream/embed/validate/health).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field

from src.core.base import TokenUsage
from src.core.constants import ProviderName


class LLMMessage(BaseModel):
    """A single message in a provider conversation."""

    role: str = Field(..., description="system, user, or assistant")
    content: str = Field(...)


class LLMRequest(BaseModel):
    """Input to a provider generate call."""

    messages: list[LLMMessage] = Field(default_factory=list)
    model: str = Field(...)
    temperature: float = Field(default=0.2, ge=0.0, le=2.0)
    max_tokens: int | None = Field(default=None, gt=0)
    response_format: str | None = Field(default=None, description="json_object, text, etc.")


class LLMResponse(BaseModel):
    """Structured output of a single provider generate call."""

    content: str
    provider: ProviderName
    model: str
    usage: TokenUsage = Field(default_factory=TokenUsage)
    latency_ms: int = Field(default=0, ge=0)
    finish_reason: str = "stop"
    raw: dict[str, Any] = Field(default_factory=dict)


class LLMError(RuntimeError):
    """Raised when a provider call fails after retries are exhausted."""


class AIProvider(ABC):
    """Interface every LLM provider implements."""

    name: ProviderName

    @abstractmethod
    def generate(self, request: LLMRequest) -> LLMResponse:
        """Return a structured completion for the given messages."""

    def stream(self, request: LLMRequest) -> Any:
        """Stream a completion (chunk iterator); optional per provider."""
        raise NotImplementedError

    def embed(self, text: str) -> list[float]:
        """Return an embedding vector for text; optional per provider."""
        raise NotImplementedError

    def validate(self, request: LLMRequest) -> bool:
        """Return True when the request is valid for this provider."""
        return bool(request.messages and request.model)

    def health(self) -> dict[str, Any]:
        """Return provider health/configuration status."""
        return {"provider": self.name.value, "healthy": True}
