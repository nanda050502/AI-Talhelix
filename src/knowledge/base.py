"""Knowledge adapter protocol and the Educational Knowledge Package.

Layer 2 of the target architecture resolves a referenced problem through
trusted repositories and builds an **Educational Knowledge Package**: original
title, difficulty, tags, constraints, editorial summary, expected algorithm,
time/space complexity, edge cases, and learning objectives. **No copyrighted
wording from an external problem statement is retained** — editorial content is
authored in this project's own words.

Provenance is honest. A profile's ``source`` (e.g. ``leetcode:236``) is recorded
only when that platform genuinely supplied the problem; otherwise the fallback
is the internal concept knowledge base (``concept:<topic>``). A profile is never
marked ``verified`` by construction — the reference must pass its examples
through the execution verification gate first.
"""

# ruff: noqa: N815  (camelCase fields intentionally mirror the V2 JSON schema)

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field


class EducationalKnowledgeProfile(BaseModel):
    """An Educational Knowledge Package resolved from a trusted repository.

    Attributes:
        source: Honest provenance (``concept:<topic>``, ``leetcode:<id>``, ...).
        platform: Which repository supplied the content (``concept``, ...).
        title: Original, non-copyrighted title for the authored assessment.
        slug: Stable identifier derived from the resolved problem.
        difficulty: EASY / MEDIUM / HARD.
        topics: Algorithmic/data-structure topics covered.
        constraints: Engineering constraints derived from the resolved problem.
        algorithm: Expected algorithmic approach.
        complexity: Time/space complexity of the expected solution.
        edgeCases: Boundary conditions the solution must handle.
        editorial: Authored educational explanation (no copyrighted wording).
        learningObjectives: Bloom-style outcomes the problem assesses.
        reference: Executable reference solution (empty when unavailable).
        examples: I/O examples used to verify the reference.
        verified: True only after the reference passes every example.
    """

    source: str = ""
    platform: str = "concept"
    title: str = ""
    slug: str = ""
    difficulty: str = "MEDIUM"
    topics: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    algorithm: str = ""
    complexity: str = ""
    edgeCases: list[str] = Field(default_factory=list)
    editorial: str = ""
    learningObjectives: list[str] = Field(default_factory=list)
    reference: str = ""
    examples: list[dict[str, Any]] = Field(default_factory=list)
    verified: bool = False


class KnowledgeAdapter(ABC):
    """Contract every repository adapter implements.

    An adapter is honest: ``search`` returns profiles for problems its platform
    genuinely holds, and ``resolve`` returns a profile only when the referenced
    problem can be identified on that platform. Offline, adapters without
    curated data return empty results rather than fabricating a match.
    """

    platform: str = ""

    @abstractmethod
    def search(
        self, topic: str, difficulty: str, limit: int = 2
    ) -> list[EducationalKnowledgeProfile]:
        """Search this platform for a topic; return matching profiles."""

    @abstractmethod
    def resolve(self, text: str) -> EducationalKnowledgeProfile | None:
        """Resolve a referenced problem (id/title) into a profile, if known."""
