"""OpenAI-compatible provider backed by the openai SDK."""

from __future__ import annotations

import time

from src.core.base import TokenUsage
from src.core.constants import ProviderName
from src.providers.base import AIProvider, LLMError, LLMRequest, LLMResponse


class OpenAIProvider(AIProvider):
    """Provider wrapper for OpenAI chat-completions-compatible APIs."""

    name = ProviderName.OPENAI

    def __init__(
        self, api_key: str, model: str = "gpt-4o-mini", base_url: str | None = None
    ) -> None:
        if not api_key:
            raise LLMError("OPENAI_API_KEY is not configured")
        self._api_key = api_key
        self._model = model
        self._base_url = base_url
        try:
            from openai import OpenAI  # type: ignore[import-not-found]

            self._client = OpenAI(api_key=api_key, base_url=base_url)
        except ImportError as exc:  # pragma: no cover
            raise LLMError("openai package is not installed") from exc

    def generate(self, request: LLMRequest) -> LLMResponse:
        start = time.perf_counter()
        payload: list[dict[str, str]] = [
            {"role": m.role, "content": m.content}
            for m in request.messages
            if m.content
        ]
        kwargs: dict = {
            "model": request.model or self._model,
            "messages": payload,
            "temperature": request.temperature,
        }
        if request.max_tokens:
            kwargs["max_tokens"] = request.max_tokens
        if request.response_format == "json_object":
            kwargs["response_format"] = {"type": "json_object"}
        try:
            response = self._client.chat.completions.create(**kwargs)  # type: ignore[arg-type]
        except Exception as exc:  # noqa: BLE001
            raise LLMError(f"OpenAI generate failed: {exc}") from exc

        elapsed_ms = int((time.perf_counter() - start) * 1000)
        choice = response.choices[0] if response.choices else None
        text = choice.message.content or "" if choice else ""
        usage = response.usage
        return LLMResponse(
            content=text,
            provider=self.name,
            model=request.model or self._model,
            usage=TokenUsage(
                input_tokens=usage.prompt_tokens if usage else 0,
                output_tokens=usage.completion_tokens if usage else 0,
            ),
            latency_ms=elapsed_ms,
            finish_reason=choice.finish_reason if choice else "stop",
        )
