"""Coding-expertise problem author.

The Problem Coder is the "coding-expertise" role in the three-model loop: given
a researched problem profile it authors the faithful question (identical to the
referenced problem — not a different version), the reference solution, and the
boilerplate contract. When a previous candidate failed verification, the tester
role routes a ``failure_context`` back here for bounded regeneration.
"""

from __future__ import annotations

from typing import Any

from src.generators.base import AgentContext, GenerationAgent
from src.providers import LLMResponse


class ProblemCoderAgent(GenerationAgent[dict]):
    """PROBLEM_CODER: author a faithful question + reference from a profile."""

    prompt_id = "PROBLEM_CODER"

    def parse(self, response: LLMResponse, context: AgentContext) -> dict:
        return self.extract_json(response.content)

    @staticmethod
    def reference_code(data: Any) -> str:
        """Extract the python source from an agent output dict."""
        if not isinstance(data, dict):
            return ""
        return str(data.get("reference_code") or "").strip()
