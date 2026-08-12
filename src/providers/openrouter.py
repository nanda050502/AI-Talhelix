"""OpenRouter provider backed by OpenAI-compatible API."""

from __future__ import annotations

from src.core.constants import ProviderName
from src.providers.base import LLMError
from src.providers.openai import OpenAIProvider


class OpenRouterProvider(OpenAIProvider):
    """Provider wrapper for OpenRouter API."""

    name = ProviderName.OPENROUTER

    def __init__(
        self,
        api_key: str,
        model: str = "deepseek/deepseek-chat",
        base_url: str = "https://openrouter.ai/api/v1",
    ) -> None:
        if not api_key:
            raise LLMError("OPENROUTER_API_KEY is not configured")
        super().__init__(api_key=api_key, model=model, base_url=base_url)
