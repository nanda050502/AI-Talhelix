"""Websearch research agent.

The Problem Researcher is the "websearch" role in the three-model loop: given a
raw user request it resolves the referenced problem and returns a complete
problem profile (statement, I/O format, constraints, examples). When a live
search-capable provider is available the agent asks the LLM; offline it consults
the curated problem library (``src.engineering.problems``) which mirrors the
same profile contract.
"""

from __future__ import annotations

from typing import Any

from src.engineering.problems import lookup_problem
from src.generators.base import AgentContext, GenerationAgent
from src.providers import LLMResponse


class ProblemResearcherAgent(GenerationAgent[dict]):
    """PROBLEM_RESEARCHER: resolve a referenced problem into a full profile."""

    prompt_id = "PROBLEM_RESEARCHER"

    def parse(self, response: LLMResponse, context: AgentContext) -> dict:
        return self.extract_json(response.content)

    @staticmethod
    def from_request(request: str) -> dict[str, Any] | None:
        """Resolve a referenced problem into a faithful profile.

        The live LeetCode GraphQL researcher runs first (real websearch for
        problem id, title slug, or title words); when it cannot resolve the
        request, the curated offline library is consulted. Both produce the
        same canonical profile contract.
        """
        from src.engineering.leetcode import from_request as leetcode_from_request

        try:
            profile = leetcode_from_request(request)
            if profile:
                return profile
        except Exception:
            pass
        return lookup_problem(request)

    @staticmethod
    def profile(data: Any) -> dict[str, Any]:
        """Coerce agent output (or library entry) into a canonical profile dict."""
        if not isinstance(data, dict):
            return {}
        required = ("title", "description", "input_format", "output_format")
        if not all(data.get(k) for k in required):
            return {}
        return {
            "id": str(data.get("id", "")),
            "slug": str(data.get("slug", "")),
            "title": str(data["title"]),
            "topics": list(data.get("topics") or []),
            "difficulty": str(data.get("difficulty", "MEDIUM")).upper(),
            "description": str(data["description"]),
            "input_format": str(data["input_format"]),
            "output_format": str(data["output_format"]),
            "constraints": list(data.get("constraints") or []),
            "examples": [
                {
                    "input": str(ex.get("input", "")),
                    "output": str(ex.get("output", "") or ex.get("expected_output", "")),
                    "explanation": str(ex.get("explanation", "")),
                }
                for ex in (data.get("examples") or [])
                if ex.get("input")
            ],
            "algorithm": str(data.get("algorithm", "")),
            "complexity": str(data.get("complexity", "")),
        }
