"""LeetCode repository adapter.

Resolves LeetCode problems into Educational Knowledge Packages. Offline this
adapter is backed by the curated problem library (``src.engineering.problems``),
whose entries genuinely are LeetCode problems (N-Queens/51, Two Sum/1, LCA/236),
so ``leetcode:<id>`` provenance is honest for those. For any other problem it
returns nothing rather than fabricating a platform claim; the resolution chain
then falls back to the internal concept knowledge base.
"""

from __future__ import annotations

from typing import Any

from src.knowledge.base import EducationalKnowledgeProfile, KnowledgeAdapter

_OBJECTIVES = [
    "Implements the expected algorithmic approach correctly",
    "Handles all stated constraints and boundary cases",
    "Produces the exact output contract in the required format",
]


def _profile_from_curated(entry: dict[str, Any]) -> EducationalKnowledgeProfile:
    """Build an Educational Knowledge Package from a curated library entry.

    Only our own layout details are retained: the external problem statement
    is never copied into the package — editorial content below is authored.
    """
    edge_cases = [description for _, description in (entry.get("test_inputs") or [])]
    editorial = (
        f"The expected solution applies {entry.get('algorithm') or 'an appropriate algorithm'} "
        f"with a worst-case complexity of {entry.get('complexity') or 'TBD'}. "
        "The candidate must respect the input/output contract and cover the "
        "boundary conditions listed."
    )
    return EducationalKnowledgeProfile(
        source=f"leetcode:{entry['id']}",
        platform="leetcode",
        title=str(entry.get("title") or ""),
        slug=str(entry.get("slug") or ""),
        difficulty=str(entry.get("difficulty") or "MEDIUM"),
        topics=list(entry.get("topics") or []),
        constraints=list(entry.get("constraints") or []),
        algorithm=str(entry.get("algorithm") or ""),
        complexity=str(entry.get("complexity") or ""),
        edgeCases=edge_cases,
        editorial=editorial,
        learningObjectives=list(_OBJECTIVES),
        reference=str(entry.get("reference") or ""),
        examples=[
            {
                "input": str(ex.get("input", "")),
                "expected_output": str(ex.get("output", "") or ex.get("expected_output", "")),
                "explanation": str(ex.get("explanation", "")),
            }
            for ex in (entry.get("examples") or [])
            if ex.get("input")
        ],
        verified=False,
    )


def _topic_matches(topic: str, profile_topics: list[str]) -> bool:
    """Compare a search topic against a profile's topics (plural-insensitive)."""
    candidate = topic.lower()
    normalized = {t.lower() for t in profile_topics}
    return candidate in normalized or candidate.rstrip("s") in normalized


class LeetCodeAdapter(KnowledgeAdapter):
    """Look up LeetCode problems; offline = curated library only."""

    platform = "leetcode"

    def search(
        self, topic: str, difficulty: str, limit: int = 2
    ) -> list[EducationalKnowledgeProfile]:
        from src.engineering.problems import lookup_problem

        matches: list[EducationalKnowledgeProfile] = []
        for key in ("n-queens", "two-sum", "lowest-common-ancestor-of-a-binary-tree"):
            entry = lookup_problem(key)
            if entry is None or not _topic_matches(topic, list(entry.get("topics") or [])):
                continue
            matches.append(_profile_from_curated(entry))
        return matches[:limit]

    def resolve(self, text: str) -> EducationalKnowledgeProfile | None:
        from src.engineering.problems import lookup_problem

        entry = lookup_problem(text)
        if entry is None or not entry.get("reference"):
            return None
        return _profile_from_curated(entry)
