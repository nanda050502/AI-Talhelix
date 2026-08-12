"""LLM-driven reference solution generation.

Phase: reference engineering. Produces a candidate reference solution for an
arbitrary question when the deterministic archetype pool (N-Queens / Two Sum /
generic sum) cannot produce a verified reference. The candidate is always
re-verified by execution before it is accepted.
"""

from __future__ import annotations

from typing import Any

from src.generators.base import AgentContext, GenerationAgent
from src.providers import LLMResponse


class ReferenceSolutionGeneratorAgent(GenerationAgent[dict]):
    """Generate a reference solution for a question via the LLM."""

    prompt_id = "REFERENCE_SOLUTION_GENERATOR"

    def parse(self, response: LLMResponse, context: AgentContext) -> dict:
        return self.extract_json(response.content)

    @staticmethod
    def candidate_code(data: Any) -> str:
        """Extract the python source from an agent output dict."""
        if not isinstance(data, dict):
            return ""
        code = data.get("code") or ""
        return str(code).strip()
