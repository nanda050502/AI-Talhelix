"""Tests for generation agents using the mock provider."""

from __future__ import annotations

import pytest

from src.generators import (
    AgentContext,
    GenerationError,
    IntentAnalyzerAgent,
    IntentNormalizerAgent,
    IntentValidatorAgent,
    QuestionGeneratorAgent,
)
from src.prompts import PromptRegistry
from src.providers import MockProvider


@pytest.fixture()
def ctx() -> AgentContext:
    return AgentContext(request_id="req-1", variables={"request": "Create a Python assessment."})


@pytest.fixture()
def registry() -> PromptRegistry:
    reg = PromptRegistry("context/prompts")
    reg.discover()
    return reg


def test_intent_analyzer_with_mock(registry: PromptRegistry) -> None:
    agent = IntentAnalyzerAgent(provider=MockProvider(), registry=registry)
    result = agent.run(AgentContext(variables={"request": "Create a Python assessment."}))
    assert result.assessmentType == "Coding"
    assert result.purpose == ""


def test_intent_extract_json_handles_fences(registry: PromptRegistry) -> None:
    agent = IntentAnalyzerAgent(provider=MockProvider(), registry=registry)
    parsed = agent.extract_json('```json\n{"a": 1}\n```')
    assert parsed == {"a": 1}


def test_intent_extract_json_invalid(registry: PromptRegistry) -> None:
    agent = IntentAnalyzerAgent(provider=MockProvider(), registry=registry)
    with pytest.raises(GenerationError):
        agent.extract_json("not json at all")


def test_agents_configured_prompt_ids() -> None:
    assert IntentAnalyzerAgent.prompt_id == "PROMPT-001"
    assert IntentNormalizerAgent.prompt_id == "PROMPT-002"
    assert IntentValidatorAgent.prompt_id == "PROMPT-003"
    assert QuestionGeneratorAgent.prompt_id == "PROMPT-008"


def test_mock_provider_returns_json_content() -> None:
    provider = MockProvider()
    response = provider.generate(provider_llm_request())
    assert response.content.startswith("{")


def provider_llm_request():
    from src.providers import LLMRequest
    from src.providers.base import LLMMessage

    return LLMRequest(
        model="mock",
        messages=[LLMMessage(role="user", content="do something")],
        response_format="json_object",
    )
