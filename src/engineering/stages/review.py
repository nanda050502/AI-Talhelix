"""Question review stage.

Owns exactly one artifact: the review verdict per question. Review runs after
every artifact (statement, reference, complexity, boilerplate, tests) has been
engineered. The stage uses the LLM review agents from ``src.generators.review``
with a deterministic completeness fallback so approval works offline.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from src.engineering.stages.base import EngineeringStage, StageContext
from src.generators.base import GenerationError
from src.generators.review import (
    EngineeringReviewAgent,
    HiddenTestReviewAgent,
    ReferenceSolutionReviewAgent,
)


def review_question(question: dict[str, Any]) -> dict[str, Any]:
    """Deterministic completeness review of a question's artifacts."""
    findings: list[str] = []
    approved = True

    if not question.get("description"):
        findings.append("Missing problem statement.")
        approved = False
    if not question.get("examples"):
        findings.append("Missing worked examples.")
        approved = False
    if not question.get("constraints"):
        findings.append("Missing constraints.")
        approved = False
    if not question.get("reference_solution"):
        findings.append("Missing reference solution.")
        approved = False
    elif not question["reference_solution"].get("verified"):
        findings.append("Reference solution not verified.")
        approved = False
    if not question.get("starter_codes"):
        findings.append("Missing starter code.")
        approved = False
    if not question.get("test_cases"):
        findings.append("Missing test cases.")
        approved = False

    return {
        "question_title": question.get("question_title", ""),
        "status": "APPROVED" if approved else "NEEDS_REVISION",
        "findings": findings,
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
    }


class ReviewStage(EngineeringStage):
    """Review every question once all its artifacts exist."""

    name = "review"

    def run(self, context: StageContext) -> None:
        questions: list[dict] = context.artifacts.get("questions", [])
        reviews = [review_question(q) for q in questions if isinstance(q, dict)]

        hidden_matrix = context.artifacts.get("hidden_tests") or []
        refs = context.artifacts.get("reference_solutions") or []
        stress = context.artifacts.get("stress_reports") or []

        engineering_review = self._engineering_review(
            questions, hidden_matrix, refs, stress, context
        )
        hidden_review = self._hidden_review(hidden_matrix, context)
        reference_reviews = [
            self._reference_review(ref, context)
            for ref in refs
        ]

        context.artifacts["reviews"] = reviews
        context.artifacts["engineering_review"] = engineering_review
        context.artifacts["hidden_review"] = hidden_review
        context.artifacts["reference_reviews"] = reference_reviews
        context.artifacts["review"] = {
            "status": "APPROVED"
            if all(
                r["status"] == "APPROVED" for r in reviews
            )
            and engineering_review["status"] == "APPROVED"
            and hidden_review["status"] == "APPROVED"
            and all(r["status"] == "APPROVED" for r in reference_reviews)
            else "NEEDS_REVISION",
            "reviews": reviews,
            "engineering_review": engineering_review,
            "hidden_review": hidden_review,
            "reference_reviews": reference_reviews,
        }

    def _engineering_review(
        self,
        questions: list[dict],
        hidden_matrix: list,
        refs: list,
        stress: list,
        context: StageContext,
    ) -> dict[str, Any]:
        from src.engineering.contracts import (
            EngineeringPackage,
            HiddenTestSpec,
            ReferenceSolutionSpec,
            StressTestReport,
        )

        package = EngineeringPackage(
            assessment={"questions": questions},
            referenceSolutions=[
                r if isinstance(r, ReferenceSolutionSpec) else ReferenceSolutionSpec(**r)
                for r in refs
            ],
            hiddenTestCases=[
                [s if isinstance(s, HiddenTestSpec) else HiddenTestSpec(**s) for s in specs]
                for specs in hidden_matrix
            ],
            stressTestReports=[
                s if isinstance(s, StressTestReport) else StressTestReport(**s) for s in stress
            ],
        )
        try:
            agent = EngineeringReviewAgent(self._provider, self._registry)
            verdict = agent.run(context)
            if verdict.get("status") in {"APPROVED", "NEEDS_REVISION"}:
                return verdict
            return EngineeringReviewAgent.deterministic(package)
        except GenerationError:
            return EngineeringReviewAgent.deterministic(package)

    def _hidden_review(self, hidden_matrix: list, context: StageContext) -> dict[str, Any]:
        try:
            agent = HiddenTestReviewAgent(self._provider, self._registry)
            verdict = agent.run(context)
            if verdict.get("status") in {"APPROVED", "NEEDS_REVISION"}:
                return verdict
            return HiddenTestReviewAgent.deterministic(hidden_matrix)
        except GenerationError:
            return HiddenTestReviewAgent.deterministic(hidden_matrix)

    def _reference_review(self, ref: Any, context: StageContext) -> dict[str, Any]:
        from src.engineering.contracts import ReferenceSolutionSpec

        spec = ref if isinstance(ref, ReferenceSolutionSpec) else ReferenceSolutionSpec(**ref)
        try:
            agent = ReferenceSolutionReviewAgent(self._provider, self._registry)
            verdict = agent.run(context)
            if verdict.get("status") in {"APPROVED", "NEEDS_REVISION"}:
                return verdict
            return ReferenceSolutionReviewAgent.deterministic(spec)
        except GenerationError:
            return ReferenceSolutionReviewAgent.deterministic(spec)
