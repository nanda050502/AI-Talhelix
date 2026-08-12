"""Assessment planning agents."""

from __future__ import annotations

from src.generators.base import AgentContext, GenerationAgent
from src.generators.contracts import AssessmentBlueprint
from src.providers import LLMResponse


class AssessmentPlannerAgent(GenerationAgent[AssessmentBlueprint]):
    """PROMPT-004: transform validated intent into an executable blueprint."""

    prompt_id = "PROMPT-004"

    def parse(self, response: LLMResponse, context: AgentContext) -> AssessmentBlueprint:
        data = self.extract_json(response.content)
        return AssessmentBlueprint(**data)


class DifficultyPlannerAgent(GenerationAgent[dict]):
    """PROMPT-005: produce the difficulty distribution and progression."""

    prompt_id = "PROMPT-005"

    def parse(self, response: LLMResponse, context: AgentContext) -> dict:
        return self.extract_json(response.content)


class TopicDistributorAgent(GenerationAgent[dict]):
    """PROMPT-006: allocate topics to questions."""

    prompt_id = "PROMPT-006"

    def parse(self, response: LLMResponse, context: AgentContext) -> dict:
        return self.extract_json(response.content)


class MarksAllocatorAgent(GenerationAgent[dict]):
    """PROMPT-007: allocate marks per question and section."""

    prompt_id = "PROMPT-007"

    def parse(self, response: LLMResponse, context: AgentContext) -> dict:
        return self.extract_json(response.content)
