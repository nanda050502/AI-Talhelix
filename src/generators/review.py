"""Review agents for the engineering package.

Phase 7: LLM-backed review of engineering artifacts. Each agent follows the
standard generation contract (render prompt, call provider, parse JSON) and
wraps the deterministic completeness review so approval still works when no
LLM provider is configured.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from src.generators.base import AgentContext, GenerationAgent
from src.providers import LLMResponse

if TYPE_CHECKING:
    from src.engineering.contracts import EngineeringPackage, ReferenceSolutionSpec


class _ReviewVerdict(dict):
    """A review verdict: status, findings, reviewed_at."""


class EngineeringReviewAgent(GenerationAgent[dict]):
    """PROMPT ASSESSMENT_REVIEWER: review the complete engineering package.

    Verdict contract: ``{status, overallScore, findings, suggestions}`` where
    ``status`` is APPROVED or NEEDS_REVISION.
    """

    prompt_id = "ASSESSMENT_REVIEWER"

    def parse(self, response: LLMResponse, context: AgentContext) -> dict:
        return self.extract_json(response.content)

    @staticmethod
    def deterministic(package: EngineeringPackage) -> dict:
        """Deterministic completeness review used as a safe fallback."""
        findings: list[str] = []
        questions = package.assessment.get("questions", []) or []
        if not questions:
            findings.append("Assessment has no questions.")
        if len(package.referenceSolutions) != len(questions):
            findings.append("Reference solution count does not match question count.")
        unverified = [
            i
            for i, ref in enumerate(package.referenceSolutions)
            if not ref.verified
        ]
        if unverified:
            findings.append(f"Unverified reference solutions at indices {unverified}.")
        for i, specs in enumerate(package.hiddenTestCases):
            if not specs:
                findings.append(f"Question {i} has no hidden tests.")
        failed = [i for i, rep in enumerate(package.stressTestReports) if rep.failed > 0]
        if failed:
            findings.append(f"Stress tests failed for questions {failed}.")
        return {
            "status": "APPROVED" if not findings else "NEEDS_REVISION",
            "overallScore": 100.0 if not findings else 60.0,
            "findings": findings,
            "suggestions": [],
        }


class ReferenceSolutionReviewAgent(GenerationAgent[dict]):
    """PROMPT QUESTION_REVIEWER: review a single reference solution."""

    prompt_id = "QUESTION_REVIEWER"

    def parse(self, response: LLMResponse, context: AgentContext) -> dict:
        return self.extract_json(response.content)

    @staticmethod
    def deterministic(spec: ReferenceSolutionSpec) -> dict:
        findings: list[str] = []
        if not spec.code.strip():
            findings.append("Reference solution is empty.")
        if not spec.verified:
            findings.append("Reference solution has not been verified by execution.")
        return {
            "status": "APPROVED" if not findings else "NEEDS_REVISION",
            "findings": findings,
        }


class HiddenTestReviewAgent(GenerationAgent[dict]):
    """PROMPT TESTCASE_REVIEWER: review the hidden test category matrix."""

    prompt_id = "TESTCASE_REVIEWER"

    def parse(self, response: LLMResponse, context: AgentContext) -> dict:
        return self.extract_json(response.content)

    @staticmethod
    def deterministic(matrix: list[list[Any]]) -> dict:
        findings: list[str] = []
        categories: set[str] = set()
        for i, specs in enumerate(matrix):
            if not specs:
                findings.append(f"Question {i} has an empty hidden-test matrix.")
                continue
            for spec in specs:
                category = (
                    spec.get("category", "")
                    if isinstance(spec, dict)
                    else getattr(spec, "category", "")
                )
                categories.add(category)
                output = (
                    spec.get("expectedOutput", "")
                    if isinstance(spec, dict)
                    else getattr(spec, "expectedOutput", "")
                )
                if not output:
                    findings.append(f"Question {i} hidden test missing expected output.")
        if len(categories) < 3:
            findings.append("Hidden-test matrix covers too few categories.")
        return {
            "status": "APPROVED" if not findings else "NEEDS_REVISION",
            "categoriesCovered": len(categories),
            "findings": findings,
        }
