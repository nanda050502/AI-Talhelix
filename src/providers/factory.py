"""Provider factory: instantiate an AIProvider from configuration."""

from __future__ import annotations

from src.config import Settings, get_settings
from src.core.constants import ProviderName
from src.providers.base import AIProvider, LLMError
from src.providers.mock import MockProvider

_PROVIDER_CLASSES = ("openrouter", "google", "deepseek", "gemini", "openai", "anthropic", "ollama")


def create_provider(
    provider: ProviderName | str | None = None,
    settings: Settings | None = None,
    model: str | None = None,
) -> AIProvider:
    """Resolve and construct a provider instance.

    The default provider is read from settings and falls back to the
    deterministic Mock provider when no API key is configured.
    """
    settings = settings or get_settings()
    try:
        name = ProviderName(provider) if provider else ProviderName(settings.default_provider)
    except ValueError as exc:
        raise LLMError(f"Unsupported provider: {provider or settings.default_provider}") from exc

    if name == ProviderName.MOCK:
        return MockProvider()

    if name == ProviderName.OPENROUTER:
        if not settings.openrouter_api_key:
            raise LLMError("openrouter provider selected but OPENROUTER_API_KEY is not configured")
        from src.providers.openrouter import OpenRouterProvider

        return OpenRouterProvider(
            settings.openrouter_api_key, model=model or settings.default_model
        )

    if name in (ProviderName.GOOGLE, ProviderName.GEMINI):
        if not settings.google_api_key:
            raise LLMError(f"{name.value} provider selected but GOOGLE_API_KEY is not configured")
        from src.providers.google import GoogleProvider

        target_model = model or settings.default_model
        if not target_model or not target_model.startswith(("gemini-", "models/")):
            raise LLMError(
                f"gemini provider requires a gemini model, got default_model={target_model!r}"
            )
        return GoogleProvider(settings.google_api_key, model=target_model)

    if name == ProviderName.DEEPSEEK:
        if not settings.deepseek_api_key:
            raise LLMError("deepseek provider selected but DEEPSEEK_API_KEY is not configured")
        from src.providers.deepseek import DeepSeekProvider

        return DeepSeekProvider(settings.deepseek_api_key, model=model or settings.default_model)

    if name == ProviderName.OPENAI:
        if not settings.openai_api_key:
            raise LLMError("openai provider selected but OPENAI_API_KEY is not configured")
        from src.providers.openai import OpenAIProvider

        return OpenAIProvider(settings.openai_api_key, model=model or settings.default_model)

    if name == ProviderName.ANTHROPIC:
        if not settings.anthropic_api_key:
            raise LLMError("anthropic provider selected but ANTHROPIC_API_KEY is not configured")
        from src.providers.anthropic import AnthropicProvider

        return AnthropicProvider(settings.anthropic_api_key, model=model or settings.default_model)

    if name == ProviderName.OLLAMA:
        from src.providers.ollama import OllamaProvider

        return OllamaProvider(
            base_url=settings.ollama_base_url,
            model=model or settings.ollama_model,
            request_timeout_seconds=settings.request_timeout_seconds,
        )

    if name == ProviderName.LOCAL:
        from src.providers.ollama import OllamaProvider

        return OllamaProvider(
            base_url=settings.ollama_base_url,
            model=model or settings.ollama_model,
            request_timeout_seconds=settings.request_timeout_seconds,
        )

    raise LLMError(f"Unsupported provider: {name}")
