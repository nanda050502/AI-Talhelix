"""Educational Knowledge Builder (Layer 2).

Builds an **Educational Knowledge Package** — original title, difficulty, tags,
constraints, editorial summary, expected algorithm, time/space complexity, edge
cases, and learning objectives — for a referenced problem or topic. **No
copyrighted wording from an external problem statement is retained**: the
package carries layout details and our own authored editorial only.

The builder owns the **verification gate**: a profile is only marked ``verified``
when its reference solution actually passes every example through the execution
sandbox (``verify_reference``). A problem with no reference is never claimed
verified; the chain degrades honestly to concept knowledge.
"""

from __future__ import annotations

from typing import Any

from src.engineering.stages.reference import verify_reference
from src.knowledge.base import EducationalKnowledgeProfile
from src.knowledge.concepts import search_concepts
from src.knowledge.registry import resolve_referenced_problem

_FALLBACK_EDITORIAL = (
    "This assessment exercises the stated algorithmic concept. The candidate "
    "should identify the appropriate approach, reason about correctness and "
    "complexity, and handle the listed boundary conditions."
)


class KnowledgeBuilder:
    """Resolve a problem into a verified Educational Knowledge Package."""

    def build(
        self,
        request: str = "",
        topic: str = "",
        difficulty: str = "MEDIUM",
    ) -> EducationalKnowledgeProfile:
        """Build a package using the honest offline resolution chain.

        ``request`` (a referenced problem) is resolved through the registered
        platform adapters; otherwise ``topic`` is grounded in the internal
        concept knowledge base. A reference present on the returned profile is
        executed against its examples before the profile is marked verified.
        """
        profile = resolve_referenced_problem(request) if request else None
        if profile is None:
            concept_profiles = search_concepts(
                topic or "Algorithms", difficulty, limit=1
            )
            profile = (concept_profiles or [EducationalKnowledgeProfile()])[0]

        if request and difficulty:
            profile.difficulty = difficulty
        if not profile.editorial:
            profile.editorial = _FALLBACK_EDITORIAL

        if profile.reference and profile.examples:
            profile.verified = self.verify(profile)
        else:
            profile.verified = False
        return profile

    @staticmethod
    def verify(profile: EducationalKnowledgeProfile) -> bool:
        """Verification gate: run the reference against the profile's examples.

        Returns True only when every example passes; an empty example suite
        never yields a verified profile (no vacuous passes).
        """
        if not profile.reference.strip():
            return False
        cases: list[dict[str, Any]] = [
            {
                "input": str(ex.get("input", "")),
                "expected_output": str(
                    ex.get("expected_output", "") or ex.get("output", "")
                ),
                "is_sample": True,
            }
            for ex in profile.examples
            if ex.get("input")
        ]
        return verify_reference(profile.reference, cases)


__all__ = ["EducationalKnowledgeProfile", "KnowledgeBuilder"]
