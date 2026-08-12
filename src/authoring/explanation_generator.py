"""Explanation Generator (Layer 3).

Authors a solution editorial for a question — the expected approach, its
correctness rationale, complexity, and key insight — entirely in this
project's own words. No copyrighted wording from an external editorial is
retained; the explanation is built deterministically from the expected
algorithm and complexity.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

_GENERIC_STEPS = (
    "Parse the input and normalize it into a well-defined internal structure.",
    "Apply the expected algorithmic strategy over that structure, maintaining "
    "the invariants the approach depends on.",
    "Produce the output in exactly the required format, handling the boundary "
    "conditions described in the constraints.",
)


class ExplanationSpec(BaseModel):
    """An authored editorial explanation for one question."""

    explanation: str = ""
    approachSteps: list[str] = Field(default_factory=list)
    complexity: str = ""
    keyInsight: str = ""


class ExplanationGenerator:
    """Produce an authored editorial from the expected algorithm/complexity."""

    def generate(
        self,
        algorithm: str = "",
        complexity: str = "",
        profile: dict[str, Any] | None = None,
    ) -> ExplanationSpec:
        """Build an explanation grounded in the resolved problem's algorithm.

        ``algorithm``/``complexity`` are preferred when given; otherwise they
        are read from the knowledge profile.
        """
        algorithm = algorithm or str((profile or {}).get("algorithm", ""))
        complexity = complexity or str((profile or {}).get("complexity", ""))
        approach_name = algorithm or "an appropriate algorithm"

        explanation = (
            f"The intended solution applies {approach_name.lower()}. The "
            "candidate should first establish the input/output contract, then "
            "reason about why the approach is correct, and finally confirm the "
            "time and space complexity stays within the stated constraints."
        )
        if complexity:
            explanation += f" The expected worst-case complexity is {complexity}."

        steps = [
            f"Identify the core algorithmic pattern: {approach_name}.",
            *list(_GENERIC_STEPS),
            f"Argue correctness and bound the cost to {complexity or 'the stated limits'}.",
        ]

        return ExplanationSpec(
            explanation=explanation,
            approachSteps=steps,
            complexity=complexity,
            keyInsight=(
                f"The deciding factor is choosing {approach_name} early and "
                "not recomputing work the constraints rule out."
            ),
        )
