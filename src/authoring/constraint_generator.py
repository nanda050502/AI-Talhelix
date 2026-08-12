"""Constraint Generator (Layer 3).

Derives a faithful constraints contract for a question — input bounds, value
ranges, time/memory limits — from the resolved problem's algorithmic identity
or, failing that, from the internal concept knowledge base. Limits are scaled
by difficulty so they are always plausible for the intended solution.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from src.knowledge.concepts import concept_for

_DIFFICULTY_LIMITS = {
    "EASY": {"time_limit_ms": 2000, "memory_limit_kb": 262144},
    "MEDIUM": {"time_limit_ms": 3000, "memory_limit_kb": 262144},
    "HARD": {"time_limit_ms": 4000, "memory_limit_kb": 524288},
}

_DIFFICULTY_INPUT_CAP = {
    "EASY": "1 <= N <= 10^3",
    "MEDIUM": "1 <= N <= 10^5",
    "HARD": "1 <= N <= 10^7",
}


class ConstraintSpec(BaseModel):
    """The constraints contract attached to one question."""

    constraints: list[str] = Field(default_factory=list)
    timeLimitMs: int = 3000
    memoryLimitKb: int = 262144
    notes: list[str] = Field(default_factory=list)


class ConstraintGenerator:
    """Produce a constraints contract for a topic/difficulty and reference."""

    def generate(
        self,
        topic: str = "",
        difficulty: str = "MEDIUM",
        profile: dict[str, Any] | None = None,
    ) -> ConstraintSpec:
        """Build constraints grounded in the resolved problem or concept base.

        A knowledge profile is authoritative when present (its constraints are
        the resolved problem's real bounds); otherwise the concept knowledge
        base supplies canonical bounds and the input cap is scaled by
        difficulty.
        """
        difficulty = str(difficulty).upper()
        limits = _DIFFICULTY_LIMITS.get(difficulty, _DIFFICULTY_LIMITS["MEDIUM"])
        constraints: list[str] = []
        notes: list[str] = []

        if profile and profile.get("constraints"):
            constraints.extend(str(c) for c in profile["constraints"])
            notes.append(
                "Constraints taken from the resolved problem profile; they are "
                "faithful to the referenced problem."
            )
        else:
            concept = concept_for(topic or "Algorithms")
            constraints.extend(str(c) for c in concept.get("constraints", []))
            constraints.append(_DIFFICULTY_INPUT_CAP[difficulty])
            notes.append(
                "Constraints derived from the internal concept knowledge base "
                "and scaled to the requested difficulty."
            )

        # Deduplicate while preserving order.
        seen: set[str] = set()
        unique: list[str] = []
        for constraint in constraints:
            if constraint not in seen:
                seen.add(constraint)
                unique.append(constraint)

        return ConstraintSpec(
            constraints=unique,
            timeLimitMs=int(limits["time_limit_ms"]),
            memoryLimitKb=int(limits["memory_limit_kb"]),
            notes=notes,
        )
