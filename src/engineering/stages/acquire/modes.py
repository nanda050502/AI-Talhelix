"""Acquisition modes.

Each mode produces an ``AcquisitionRecord``:

- ``search``  : consult trusted repositories, extract engineering insights.
                The system never copies a problem statement; it engineers an
                original assessment inspired by the underlying concept.
- ``original``: design a completely new problem with no repository reference.
- ``hybrid``  : search for insights, then create a completely new problem
                using those insights. This is the recommended default because
                it maximizes quality while maintaining originality.
"""

from __future__ import annotations

from src.engineering.contracts import AcquisitionInsights, AcquisitionRecord
from src.engineering.stages.acquire.repositories import (
    RepositoryResult,
    search_repositories,
)


def _source_refs(matches: list[RepositoryResult], topic: str) -> list[str]:
    """Honest per-match provenance: never fabricated platform refs.

    Each result records the source it actually consulted — ``concept:<topic>``
    for the internal knowledge base, ``<platform>:<id>`` for a platform adapter
    that genuinely held the problem. A match without an explicit source falls
    back to the concept identifier for the topic.
    """
    if not matches:
        return []
    fallback = f"concept:{topic.lower().replace(' ', '-')}"
    return [match.source_ref or fallback for match in matches]


def acquire_search(
    topic: str, difficulty: str, request: str = ""
) -> AcquisitionRecord:
    """Search mode: extract engineering insights from trusted repositories."""
    matches = search_repositories(topic, difficulty)
    insights = matches[0].insights if matches else AcquisitionInsights(
        algorithm="", difficulty=difficulty
    )
    return AcquisitionRecord(
        mode="search",
        sourceRefs=_source_refs(matches, topic),
        insights=insights,
        rationale=(
            f"Consulted the internal concept knowledge base for topic '{topic}' "
            f"at {difficulty} difficulty; extracted algorithmic insights "
            "to ground an original assessment. No external problem statement "
            "was copied."
        )
        if matches
        else f"No reference found for '{topic}'; falling back to original design.",
    )


def acquire_original(
    topic: str, difficulty: str, request: str = ""
) -> AcquisitionRecord:
    """Original mode: independently design a brand-new problem."""
    return AcquisitionRecord(
        mode="original",
        sourceRefs=[],
        insights=AcquisitionInsights(
            algorithm="TBD by algorithm selection",
            difficulty=difficulty,
            constraints=[],
            complexity="",
            edgeCases=[],
            evaluationObjectives=[
                "Assesses novel problem-solving",
                "Measures algorithmic design from first principles",
            ],
            inspiration="Original concept requested by user or absent from repositories",
        ),
        rationale=(
            f"User requested originality for '{topic}' at {difficulty}; the platform "
            "engineered a completely new problem with no repository reference."
        ),
    )


def acquire_hybrid(
    topic: str, difficulty: str, request: str = ""
) -> AcquisitionRecord:
    """Hybrid mode (default): search for insight, then author an original problem."""
    matches = search_repositories(topic, difficulty)
    insights = matches[0].insights if matches else AcquisitionInsights(
        algorithm="", difficulty=difficulty
    )
    return AcquisitionRecord(
        mode="hybrid",
        sourceRefs=_source_refs(matches, topic),
        insights=insights,
        rationale=(
            f"Consulted the internal concept knowledge base for '{topic}' at "
            f"{difficulty}; extracted algorithmic insights and engineered a new, "
            "original problem from them."
        ),
    )
