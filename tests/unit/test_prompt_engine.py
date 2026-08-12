"""Unit tests for the prompt engine (registry, loader, renderer)."""

from __future__ import annotations

import pytest

from src.prompts import (
    PromptNotFoundError,
    PromptRegistry,
    PromptRenderError,
    load_prompt,
    render_prompt,
    render_template,
)
from src.prompts.renderer import RenderedPrompt


@pytest.fixture()
def registry() -> PromptRegistry:
    reg = PromptRegistry("context/prompts")
    reg.discover()
    return reg


def test_registry_discovers_prompts(registry: PromptRegistry) -> None:
    assert len(registry.all()) > 0
    assert "intent" in registry.categories()
    assert "planner" in registry.categories()


def test_registry_get_by_id(registry: PromptRegistry) -> None:
    spec = registry.get("PROMPT-001")
    assert spec.name == "INTENT_ANALYZER"
    assert spec.category == "intent"


def test_registry_unknown_id_raises(registry: PromptRegistry) -> None:
    with pytest.raises(PromptNotFoundError):
        registry.get("NOPE-999")


def test_registry_get_by_name(registry: PromptRegistry) -> None:
    spec = registry.get_by_name("ASSESSMENT_JSON_BUILDER")
    assert spec.category == "builder"


def test_load_prompt_returns_model(registry: PromptRegistry) -> None:
    spec = registry.get("PROMPT-001")
    prompt = load_prompt(spec)
    assert prompt.name == "INTENT_ANALYZER"
    assert "Mission" in prompt.system_prompt
    assert prompt.metadata["prompt_id"] == "PROMPT-001"


def test_render_template_substitutes() -> None:
    template = "Title: {{assessment_title}}, count={{question_count}}"
    rendered = render_template(template, {"assessment_title": "Arrays", "question_count": 5})
    assert rendered == "Title: Arrays, count=5"


def test_render_template_json_values() -> None:
    rendered = render_template("data={{topics}}", {"topics": ["arrays", "dp"]})
    assert '"arrays"' in rendered


def test_render_template_missing_variable() -> None:
    with pytest.raises(PromptRenderError):
        render_template("{{missing}}", {})


def test_render_prompt_builds_messages(registry: PromptRegistry) -> None:
    spec = registry.get("PROMPT-001")
    prompt = load_prompt(spec)
    rendered: RenderedPrompt = render_prompt(prompt, {"request": "Create a Python assessment."})
    messages = rendered.messages()
    assert messages[0]["role"] == "system"
    assert messages[0]["content"]
