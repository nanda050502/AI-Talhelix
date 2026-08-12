"""Intent understanding agents."""

from __future__ import annotations

from src.generators.base import AgentContext, GenerationAgent, GenerationError
from src.generators.contracts import IntentObject, IntentValidation
from src.providers import LLMResponse


class IntentAnalyzerAgent(GenerationAgent[IntentObject]):
    """PROMPT-001: interpret a raw user request into an Intent Object."""

    prompt_id = "PROMPT-001"

    def parse(self, response: LLMResponse, context: AgentContext) -> IntentObject:
        data = self.extract_json(response.content)
        if data.get("status") == "needs_clarification":
            raise GenerationError("Intent requires clarification")
        return IntentObject(**data)


class IntentNormalizerAgent(GenerationAgent[IntentObject]):
    """PROMPT-002: normalize a raw intent into canonical form."""

    prompt_id = "PROMPT-002"

    def parse(self, response: LLMResponse, context: AgentContext) -> IntentObject:
        data = self.extract_json(response.content)
        if data.get("status") in ("normalization_failed", "schema_error"):
            raise GenerationError("Intent normalization failed")
        return IntentObject(**data)


class IntentValidatorAgent(GenerationAgent[IntentValidation]):
    """PROMPT-003: validate a normalized intent for planning readiness."""

    prompt_id = "PROMPT-003"

    def parse(self, response: LLMResponse, context: AgentContext) -> IntentValidation:
        data = self.extract_json(response.content)
        return IntentValidation(**data)
