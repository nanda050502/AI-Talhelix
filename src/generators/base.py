"""Base generation agent: renders a prompt and calls a provider.

Every specialized agent follows the same contract: build variables, render the
prompt from the registry, invoke the LLM provider, and parse the structured
JSON output. Agent subclasses only provide the prompt ID and output parsing.
"""

from __future__ import annotations

import json
import re
from typing import Any, Generic, TypeVar

from src.core.base import TokenUsage
from src.prompts import PromptRegistry, load_prompt, render_prompt
from src.providers import AIProvider, LLMRequest, LLMResponse
from src.providers.base import LLMMessage

T = TypeVar("T")

_JSON_BLOCK_RE = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL)


class GenerationError(RuntimeError):
    """Raised when an agent cannot produce a valid structured output."""


class AgentContext:
    """Execution context handed to every agent (AI_ORCHESTRATION.md)."""

    def __init__(
        self,
        request_id: str = "",
        session_id: str = "",
        organization_id: str | None = None,
        variables: dict[str, Any] | None = None,
    ) -> None:
        self.request_id = request_id
        self.session_id = session_id
        self.organization_id = organization_id
        self.variables = variables or {}
        self.artifacts: dict[str, Any] = {}


class GenerationAgent(Generic[T]):
    """Template for an agent that produces one structured output.

    Subclasses set ``prompt_id`` and implement ``parse`` to convert the raw
    provider text into the typed contract ``T``.
    """

    prompt_id: str = ""

    def __init__(
        self,
        provider: AIProvider,
        registry: PromptRegistry,
        max_tokens: int = 8192,
    ) -> None:
        self._provider = provider
        self._registry = registry
        self._max_tokens = max_tokens

    def run(self, context: AgentContext) -> T:
        """Execute the agent: render, generate, and parse with retries."""
        prompt = load_prompt(self._registry.get(self.prompt_id))
        rendered = render_prompt(prompt, context.variables)
        request = LLMRequest(
            messages=[
                LLMMessage(role=m["role"], content=m["content"]) for m in rendered.messages()
            ],
            model=self._provider_model(),
            temperature=0.2,
            max_tokens=self._max_tokens,
            response_format="json_object",
        )
        last_error: Exception | None = None
        for attempt in range(2):
            try:
                response = self._provider.generate(request)
                return self.parse(response, context)
            except Exception as exc:
                last_error = exc
                if attempt == 0:
                    request.temperature = 0.0
        raise GenerationError(f"Agent '{self.__class__.__name__}' failed: {last_error}") from last_error

    def parse(self, response: LLMResponse, context: AgentContext) -> T:
        """Parse a provider response into the output contract."""
        raise NotImplementedError

    def _provider_model(self) -> str:
        return getattr(self._provider, "_model", "default")

    @staticmethod
    def extract_json(text: str) -> Any:
        """Extract a JSON document from provider text (handles code fences and extra text)."""
        cleaned = text.strip()
        match = _JSON_BLOCK_RE.search(cleaned)
        if match:
            cleaned = match.group(1).strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

        start_brace = cleaned.find("{")
        start_bracket = cleaned.find("[")
        if start_brace != -1 and (start_bracket == -1 or start_brace < start_bracket):
            end_brace = cleaned.rfind("}")
            if end_brace > start_brace:
                try:
                    return json.loads(cleaned[start_brace : end_brace + 1])
                except json.JSONDecodeError:
                    pass
        if start_bracket != -1:
            end_bracket = cleaned.rfind("]")
            if end_bracket > start_bracket:
                try:
                    return json.loads(cleaned[start_bracket : end_bracket + 1])
                except json.JSONDecodeError:
                    pass

        raise GenerationError(f"Provider returned invalid JSON: {text[:200]}")


def token_usage_from_response(response: LLMResponse) -> TokenUsage:
    """Return the token usage recorded on a provider response."""
    return response.usage
