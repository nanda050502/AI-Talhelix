"""Review agents producing structured review verdicts.

Follows ``context/prompts/review/``. Each reviewer inspects a generated
artifact and returns a structured decision (approve / needs revisions / reject)
with a list of findings.
"""

from __future__ import annotations

from src.generators.base import AgentContext, GenerationAgent
from src.providers import LLMResponse


class ReviewVerdict(dict):
    """Convenience wrapper over the review output payload."""

    @property
    def status(self) -> str:
        return str(self.get("status", "PENDING"))

    @property
    def passed(self) -> bool:
        return self.get("status") in ("APPROVED", "APPROVE", "PASSED")

    @property
    def score(self) -> int:
        return int(self.get("score", 0))


class QuestionReviewerAgent(GenerationAgent[ReviewVerdict]):
    """Review generated questions for quality, correctness, and coverage."""

    prompt_id = "QUESTION_REVIEWER"

    def parse(self, response: LLMResponse, context: AgentContext) -> ReviewVerdict:
        return ReviewVerdict(self.extract_json(response.content))


class StarterCodeReviewerAgent(GenerationAgent[ReviewVerdict]):
    """Review starter code for compile-readiness and platform compatibility."""

    prompt_id = "STARTER_CODE_REVIEWER"

    def parse(self, response: LLMResponse, context: AgentContext) -> ReviewVerdict:
        return ReviewVerdict(self.extract_json(response.content))


class TestcaseReviewerAgent(GenerationAgent[ReviewVerdict]):
    """Review test cases for coverage, correctness, and determinism."""

    prompt_id = "TESTCASE_REVIEWER"

    def parse(self, response: LLMResponse, context: AgentContext) -> ReviewVerdict:
        return ReviewVerdict(self.extract_json(response.content))


class AssessmentReviewerAgent(GenerationAgent[ReviewVerdict]):
    """Review the full assembled assessment for cohesion and readiness."""

    prompt_id = "ASSESSMENT_REVIEWER"

    def parse(self, response: LLMResponse, context: AgentContext) -> ReviewVerdict:
        return ReviewVerdict(self.extract_json(response.content))
