"""DeepSeek provider backed by OpenAI-compatible API."""

from __future__ import annotations

from src.core.constants import ProviderName
from src.providers.base import LLMError
from src.providers.openai import OpenAIProvider


class DeepSeekProvider(OpenAIProvider):
    """Provider wrapper for DeepSeek API."""

    name = ProviderName.DEEPSEEK

    def __init__(
        self,
        api_key: str,
        model: str = "deepseek-chat",
        base_url: str = "https://api.deepseek.com",
    ) -> None:
        if not api_key:
            raise LLMError("DEEPSEEK_API_KEY is not configured")
        super().__init__(api_key=api_key, model=model, base_url=base_url)
