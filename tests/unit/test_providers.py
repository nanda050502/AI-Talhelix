"""Unit tests for the LLM provider layer."""

from __future__ import annotations

import pytest

from src.core.constants import ProviderName
from src.providers import LLMError, LLMRequest, MockProvider, create_provider
from src.providers.base import LLMMessage
from src.providers.factory import _PROVIDER_CLASSES


@pytest.fixture()
def llm_request() -> LLMRequest:
    return LLMRequest(
        model="mock-model",
        messages=[
            LLMMessage(role="system", content="You are an assessment planner."),
            LLMMessage(role="user", content="Create a Python assessment."),
        ],
        response_format="json_object",
    )


def test_mock_provider_generate(llm_request: LLMRequest) -> None:
    provider = MockProvider()
    response = provider.generate(llm_request)
    assert response.provider == ProviderName.MOCK
    assert response.content
    assert response.usage.total_tokens > 0


def test_mock_provider_validates(llm_request: LLMRequest) -> None:
    provider = MockProvider()
    assert provider.validate(llm_request) is True


def test_mock_provider_health() -> None:
    provider = MockProvider()
    health = provider.health()
    assert health["healthy"] is True


def test_create_provider_default_resolves_from_settings() -> None:
    from src.config import Settings
    from src.providers.google import GoogleProvider

    settings = Settings(
        default_provider="gemini",
        google_api_key="test-key",
        default_model="gemini-3-flash-preview",
    )
    provider = create_provider(settings=settings)
    assert isinstance(provider, GoogleProvider)
    assert provider._model == "gemini-3-flash-preview"


def test_create_provider_gemini_rejects_non_gemini_model() -> None:
    from src.config import Settings

    settings = Settings(
        default_provider="gemini",
        google_api_key="test-key",
        default_model="deepseek/deepseek-chat",
    )
    with pytest.raises(LLMError):
        create_provider(settings=settings)


def test_create_provider_explicit_mock() -> None:
    provider = create_provider(provider="mock")
    assert isinstance(provider, MockProvider)


def test_create_provider_unsupported_raises() -> None:
    with pytest.raises(LLMError):
        create_provider(provider="nonexistent")  # type: ignore[arg-type]


def test_configured_real_provider_requires_key() -> None:
    from src.config import Settings

    for p in ("openrouter", "google", "deepseek", "gemini", "openai", "anthropic"):
        settings = Settings(
            default_provider=p,
            openrouter_api_key="",
            google_api_key="",
            deepseek_api_key="",
            openai_api_key="",
            anthropic_api_key="",
        )
        with pytest.raises(LLMError):
            create_provider(settings=settings)


def test_provider_classes_declared() -> None:
    assert set(_PROVIDER_CLASSES) == {
        "openrouter",
        "google",
        "deepseek",
        "gemini",
        "openai",
        "anthropic",
        "ollama",
    }


def test_create_provider_ollama_resolves_from_settings() -> None:
    from src.config import Settings
    from src.providers.ollama import OllamaProvider

    settings = Settings(
        default_provider="ollama",
        ollama_base_url="http://localhost:11434",
        ollama_model="qwen2.5:7b-instruct",
    )
    provider = create_provider(settings=settings)
    assert isinstance(provider, OllamaProvider)
    assert provider._model == "qwen2.5:7b-instruct"
    assert provider._base_url == "http://localhost:11434"


def test_create_provider_local_alias_resolves_to_ollama() -> None:
    from src.config import Settings
    from src.providers.ollama import OllamaProvider

    settings = Settings(default_provider="local", ollama_model="qwen2.5:3b-instruct")
    provider = create_provider(settings=settings)
    assert isinstance(provider, OllamaProvider)
    assert provider._model == "qwen2.5:3b-instruct"

