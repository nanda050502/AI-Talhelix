"""Anthropic provider backed by the anthropic SDK."""

from __future__ import annotations

import time

from src.core.base import TokenUsage
from src.core.constants import ProviderName
from src.providers.base import AIProvider, LLMError, LLMRequest, LLMResponse


class AnthropicProvider(AIProvider):
    """Provider wrapper for Anthropic Claude models."""

    name = ProviderName.ANTHROPIC

    def __init__(self, api_key: str, model: str = "claude-3-5-sonnet-latest") -> None:
        if not api_key:
            raise LLMError("ANTHROPIC_API_KEY is not configured")
        self._api_key = api_key
        self._model = model
        try:
            import anthropic  # type: ignore[import-not-found]

            self._client = anthropic.Anthropic(api_key=api_key)  # type: ignore[attr-defined]
        except ImportError as exc:  # pragma: no cover
            raise LLMError("anthropic package is not installed") from exc

    def generate(self, request: LLMRequest) -> LLMResponse:
        start = time.perf_counter()
        system = "\n\n".join(m.content for m in request.messages if m.role == "system")
        user = "\n\n".join(m.content for m in request.messages if m.role == "user")
        try:
            response = self._client.messages.create(  # type: ignore[attr-defined]
                model=request.model or self._model,
                max_tokens=request.max_tokens or 4096,
                system=system or None,
                messages=[{"role": "user", "content": user}] if user else [],
                temperature=request.temperature,
            )
        except Exception as exc:  # noqa: BLE001
            raise LLMError(f"Anthropic generate failed: {exc}") from exc

        elapsed_ms = int((time.perf_counter() - start) * 1000)
        text = "".join(block.text for block in response.content if block.type == "text")
        usage = response.usage
        return LLMResponse(
            content=text,
            provider=self.name,
            model=request.model or self._model,
            usage=TokenUsage(
                input_tokens=usage.input_tokens if usage else 0,
                output_tokens=usage.output_tokens if usage else 0,
            ),
            latency_ms=elapsed_ms,
            finish_reason=response.stop_reason or "stop",
        )
