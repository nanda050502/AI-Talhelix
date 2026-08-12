"""Google Gemini provider backed by the google-genai SDK.

The SDK import is deferred so the rest of the platform imports cleanly when the
dependency is not installed or no API key is configured.
"""

from __future__ import annotations

import time
from typing import Any

from src.core.base import TokenUsage
from src.core.constants import ProviderName
from src.providers.base import AIProvider, LLMError, LLMRequest, LLMResponse


class GeminiProvider(AIProvider):
    """Provider wrapper for Google Gemini models."""

    name = ProviderName.GEMINI

    def __init__(self, api_key: str, model: str = "gemini-3-flash-preview") -> None:
        if not api_key:
            raise LLMError("GEMINI_API_KEY is not configured")
        self._api_key = api_key
        self._model = model
        try:
            from google import genai  # type: ignore[import-not-found]

            self._client = genai.Client(api_key=api_key)
        except ImportError as exc:  # pragma: no cover
            raise LLMError("google-genai package is not installed") from exc

    def generate(self, request: LLMRequest) -> LLMResponse:
        start = time.perf_counter()
        payload = [{"role": m.role, "parts": [{"text": m.content}]} for m in request.messages]
        try:
            response = self._client.models.generate_content(
                model=request.model or self._model,
                contents=payload,
                config={"response_mime_type": "application/json"}
                if request.response_format == "json_object"
                else None,
            )
        except Exception as exc:  # noqa: BLE001
            raise LLMError(f"Gemini generate failed: {exc}") from exc

        elapsed_ms = int((time.perf_counter() - start) * 1000)
        text = response.text or ""
        usage_data: dict[str, Any] = getattr(response, "usage_metadata", None) or {}
        usage = TokenUsage(
            input_tokens=int(getattr(usage_data, "prompt_token_count", 0) or 0),
            output_tokens=int(getattr(usage_data, "candidates_token_count", 0) or 0),
        )
        usage.total_tokens = usage.input_tokens + usage.output_tokens
        return LLMResponse(
            content=text,
            provider=self.name,
            model=request.model or self._model,
            usage=usage,
            latency_ms=elapsed_ms,
        )
