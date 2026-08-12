"""Metadata generation agent."""

from __future__ import annotations

from src.generators.base import AgentContext, GenerationAgent
from src.providers import LLMResponse


class MetadataGeneratorAgent(GenerationAgent[dict]):
    """Generate administrative assessment metadata (title, tags, config)."""

    prompt_id = "METADATA_GENERATOR"

    def parse(self, response: LLMResponse, context: AgentContext) -> dict:
        return self.extract_json(response.content)
