"""Prompt renderer: variable interpolation and message building.

Interpolates ``{{variable}}`` placeholders defined by the prompt engineering
standard and produces the concrete message payloads sent to LLM providers.
"""

from __future__ import annotations

import json
import re
from typing import Any, Mapping

from pydantic import BaseModel

from src.models.prompt import Prompt
from src.prompts.errors import PromptRenderError

_VARIABLE_RE = re.compile(r"\{\{\s*([a-zA-Z0-9_.]+)\s*\}\}")


class RenderedPrompt(BaseModel):
    """A fully interpolated prompt ready for a provider call."""

    system: str
    user: str = ""
    variables: dict[str, Any] = {}

    def messages(self) -> list[dict[str, str]]:
        """Return the provider-agnostic message list (system, then user)."""
        messages: list[dict[str, str]] = []
        if self.system:
            messages.append({"role": "system", "content": self.system})
        if self.user:
            messages.append({"role": "user", "content": self.user})
        return messages


def render_template(template: str, variables: Mapping[str, Any]) -> str:
    """Replace ``{{name}}`` placeholders with rendered values."""

    def _replace(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in variables:
            raise PromptRenderError(f"Missing variable: {key}")
        value = variables[key]
        if isinstance(value, (dict, list)):
            return json.dumps(value, ensure_ascii=False, indent=2)
        return str(value)

    return _VARIABLE_RE.sub(_replace, template)


def render_prompt(prompt: Prompt, variables: Mapping[str, Any]) -> RenderedPrompt:
    """Interpolate a loaded prompt with a variable mapping."""
    system = render_template(prompt.system_prompt, variables)
    user = render_template(prompt.prompt_text, variables)
    return RenderedPrompt(system=system, user=user, variables=dict(variables))


class PromptRenderer:
    """Service wrapper around prompt interpolation."""

    def render(self, prompt: Prompt, variables: Mapping[str, Any]) -> RenderedPrompt:
        """Render a prompt; ``render_prompt`` with a friendly entry point."""
        return render_prompt(prompt, variables)
