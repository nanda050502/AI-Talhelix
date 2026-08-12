"""Blueprint question-plan helpers.

The planner produces a per-question ``questionPlan`` (topic, difficulty, marks,
expected complexity). These helpers normalize that plan so every downstream
stage (acquisition, algorithm, questions) honors the plan per question instead
of falling back to uniform intent-level values.
"""

from __future__ import annotations

from typing import Any


def plan_entries(blueprint: Any) -> list[dict[str, Any]]:
    """Return the question-plan entries as plain dicts, in order."""
    if not isinstance(blueprint, dict):
        return []
    plan = blueprint.get("questionPlan") or []
    entries: list[dict[str, Any]] = []
    for entry in plan:
        if isinstance(entry, dict):
            entries.append(entry)
        elif hasattr(entry, "model_dump"):
            entries.append(entry.model_dump())
    return entries


def entry_for(blueprint: Any, index: int) -> dict[str, Any]:
    """Return the question-plan entry for ``index``, or an empty dict."""
    entries = plan_entries(blueprint)
    if 0 <= index < len(entries):
        return entries[index]
    return {}


def normalize_difficulty(value: Any, default: str = "MEDIUM") -> str:
    """Normalize a difficulty token to a canonical uppercase value."""
    text = str(value or "").strip()
    lowered = text.lower()
    if lowered in {"easy", "medium", "hard", "mixed"}:
        return lowered.upper()
    if "easy" in lowered or "beginner" in lowered:
        return "EASY"
    if "hard" in lowered or "advanced" in lowered or "senior" in lowered:
        return "HARD"
    if "medium" in lowered:
        return "MEDIUM"
    if text:
        return text.upper()
    return default
