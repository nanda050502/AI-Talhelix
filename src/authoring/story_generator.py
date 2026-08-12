"""Story Generator (Layer 3).

Wraps an algorithmic problem in an original, difficulty-appropriate narrative
so the assessment reads like a real engineering scenario. The narrative is
authored deterministically in this project's own words — never copied from an
external problem statement — and stays topic-agnostic when no profile detail
is available.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

_DIFFICULTY_LABELS = {
    "EASY": "a routine engineering task",
    "MEDIUM": "a focused engineering challenge",
    "HARD": "a demanding systems problem",
}

# Narrative archetypes keyed by a deterministic topic hash.
_ARCHETYPES = (
    "You lead a data pipeline team and a service must process {subject} under "
    "strict latency budgets; every millisecond spent in the wrong place shows "
    "up in production.",
    "A logistics platform relies on your algorithms to make decisions for "
    "millions of {subject}-related events each hour, and a single inefficient "
    "path stalls the whole flow.",
    "A fintech reviewer asks your team to validate {subject} handling with "
    "audit-grade rigor before anything ships to customers.",
    "A scale-up just hired you to design the {subject} layer of their core "
    "engine, and the interview board wants to see production thinking, not "
    "toy code.",
)

_SUBJECT_MAP = {
    "graph": "graph traversal",
    "sorting": "sorting",
    "binary search": "binary search",
    "dynamic programming": "dynamic programming",
    "dp": "dynamic programming",
    "tree": "tree navigation",
    "array": "array processing",
    "hash": "hash-based lookup",
    "string": "string processing",
    "recursion": "recursive decomposition",
    "backtracking": "backtracking search",
    "shortest path": "shortest-path routing",
}


class StorySpec(BaseModel):
    """An original narrative wrapper for one question."""

    story: str = ""
    protagonist: str = ""
    setting: str = ""
    narrativePurpose: str = ""
    difficulty: str = ""


def _subject(topic: str) -> str:
    lowered = (topic or "").lower().strip()
    if not lowered:
        return "algorithmic processing"
    for key, label in _SUBJECT_MAP.items():
        if key in lowered:
            return label
    return f"{topic} processing"


class StoryGenerator:
    """Produce an original story for a question's topic and difficulty."""

    def generate(
        self,
        topic: str = "",
        difficulty: str = "MEDIUM",
        profile: dict[str, Any] | None = None,
    ) -> StorySpec:
        """Generate a story grounded in the topic and difficulty.

        ``profile`` (an ``EducationalKnowledgeProfile``) may sharpen the
        narrative with the resolved problem's real algorithmic identity; the
        story text itself is always authored original wording.
        """
        difficulty = str(difficulty).upper()
        subject = _subject(topic)
        archetype = _ARCHETYPES[hash((topic or "general") + difficulty) % len(_ARCHETYPES)]
        story = archetype.format(subject=subject)

        purpose = (
            f"Evaluate the candidate's ability to apply {subject} at "
            f"{_DIFFICULTY_LABELS.get(difficulty, 'a focused engineering challenge')} "
            "with correct complexity and edge-case handling."
        )
        if profile and profile.get("algorithm"):
            purpose += (
                f" The expected approach is {str(profile['algorithm']).lower()}."
            )
        return StorySpec(
            story=story,
            protagonist="a senior software engineer",
            setting="a production engineering environment",
            narrativePurpose=purpose,
            difficulty=difficulty,
        )
