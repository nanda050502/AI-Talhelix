"""Assessment generator and JSON builder."""

from __future__ import annotations

from src.generators.base import AgentContext, GenerationAgent
from src.generators.contracts import AssessmentPackage
from src.providers import LLMResponse


class AssessmentGeneratorAgent(GenerationAgent[dict]):
    """Assemble all validated artifacts into a complete assessment package."""

    prompt_id = "ASSESSMENT_GENERATOR"

    def parse(self, response: LLMResponse, context: AgentContext) -> dict:
        return self.extract_json(response.content)


class AssessmentJsonBuilder(GenerationAgent[AssessmentPackage]):
    """Assemble artifacts into the final platform-compatible assessment JSON.

    This is a deterministic transformation; it prioritizes locally assembled
    data over a provider call when the artifacts are already present.
    """

    prompt_id = "ASSESSMENT_JSON_BUILDER"

    def run(self, context: AgentContext) -> AssessmentPackage:
        artifacts = context.artifacts
        package = AssessmentPackage(
            assessment_title=artifacts.get("assessment_title", ""),
            assessment_description=artifacts.get("assessment_description", ""),
            duration_minutes=artifacts.get("duration_minutes", 0),
            passing_score=artifacts.get("passing_score", 0),
            seb_enabled=artifacts.get("seb_enabled", False),
            questions=artifacts.get("questions", []),
        )
        return package

    def parse(self, response: LLMResponse, context: AgentContext) -> AssessmentPackage:
        data = self.extract_json(response.content)
        return AssessmentPackage(**data)
