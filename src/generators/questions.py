"""Question, starter code, and test case generation agents."""

from __future__ import annotations

from src.generators.base import AgentContext, GenerationAgent
from src.generators.contracts import QuestionSpec
from src.providers import LLMResponse


class QuestionGeneratorAgent(GenerationAgent[QuestionSpec]):
    """PROMPT-008: generate a complete question specification."""

    prompt_id = "PROMPT-008"

    def parse(self, response: LLMResponse, context: AgentContext) -> QuestionSpec:
        data = self.extract_json(response.content)
        return QuestionSpec(**data)


class StarterCodeGeneratorAgent(GenerationAgent[dict]):
    """Generate language-specific starter code for a question."""

    prompt_id = "STARTER_CODE_GENERATOR"

    def parse(self, response: LLMResponse, context: AgentContext) -> dict:
        return self.extract_json(response.content)


class TestCaseGeneratorAgent(GenerationAgent[dict]):
    """Generate sample and boundary test cases for a question."""

    prompt_id = "TESTCASE_GENERATOR"

    def parse(self, response: LLMResponse, context: AgentContext) -> dict:
        return self.extract_json(response.content)


class HiddenTestGeneratorAgent(GenerationAgent[dict]):
    """Generate validation-only hidden test cases for a question."""

    prompt_id = "HIDDEN_TEST_GENERATOR"

    def parse(self, response: LLMResponse, context: AgentContext) -> dict:
        return self.extract_json(response.content)
