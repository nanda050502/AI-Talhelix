"""Trusted programming problem repositories (search adapters).

The purpose of searching is understanding, not copying. Each adapter looks up
an underlying algorithmic concept for a topic/difficulty and returns
engineering insights. The concept knowledge base and the platform adapters
live in the knowledge layer (``src.knowledge``) and are deterministic stubs
that exercise the full search contract without network access.

Provenance is honest and per-result: the internal concept knowledge base is
always consulted first (``concept``); a platform adapter adds a result only
when it genuinely holds the problem (e.g. ``leetcode:<id>`` for a curated
LeetCode problem). No result ever claims a platform that was not actually
sourced.
"""

from __future__ import annotations

from dataclasses import dataclass

from src.engineering.contracts import AcquisitionInsights
from src.knowledge import search_knowledge

# The internal concept knowledge base is the only source guaranteed offline.
# Platform adapters (leetcode, hackerrank, gfg) are registered in the
# knowledge layer and add results with their own honest provenance.
_REPOSITORIES = ("concept",)

_EVALUATION_OBJECTIVES = [
    "Measures correct algorithmic reasoning",
    "Validates worst-case complexity understanding",
    "Assesses edge-case handling",
]


@dataclass
class RepositoryResult:
    """A single repository match with provenance."""

    repository: str
    title: str
    difficulty: str
    insights: AcquisitionInsights
    source_ref: str = ""


def _insights_from_profile(
    algorithm: str,
    difficulty: str,
    constraints: list[str],
    complexity: str,
    edge_cases: list[str],
    inspiration: str,
) -> AcquisitionInsights:
    return AcquisitionInsights(
        algorithm=algorithm,
        difficulty=difficulty,
        constraints=list(constraints),
        complexity=complexity,
        edgeCases=list(edge_cases),
        evaluationObjectives=list(_EVALUATION_OBJECTIVES),
        inspiration=inspiration or algorithm,
    )


def search_repositories(
    topic: str, difficulty: str, limit: int = 2
) -> list[RepositoryResult]:
    """Search trusted repositories for a topic and return engineering insights.

    The internal concept knowledge base always grounds the topic first (one
    result). Registered platform adapters may add one result per problem they
    genuinely hold, each carrying its own ``<platform>:<id>`` provenance. The
    total is capped at ``limit``.
    """
    profiles = search_knowledge(topic, difficulty, limit=limit)
    results: list[RepositoryResult] = []
    for profile in profiles:
        results.append(
            RepositoryResult(
                repository=profile.platform,
                title=profile.title,
                difficulty=difficulty,
                insights=_insights_from_profile(
                    algorithm=profile.algorithm,
                    difficulty=difficulty,
                    constraints=profile.constraints,
                    complexity=profile.complexity,
                    edge_cases=profile.edgeCases,
                    inspiration=profile.editorial,
                ),
                source_ref=profile.source,
            )
        )
    return results
