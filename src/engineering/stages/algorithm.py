"""Algorithm selection stage.

Owns exactly one artifact: the finalized algorithm selection per planned
question. Runs after acquisition and before statement/examples engineering so
the rule "never generate examples before the algorithm has been finalized" is
enforced by ordering. The question stage attaches each selection to its spec.
"""

from __future__ import annotations

from typing import Any

from src.engineering.stages.base import EngineeringStage, StageContext
from src.engineering.stages.plan import entry_for, normalize_difficulty, plan_entries
from src.generators.contracts import IntentObject


class AlgorithmStage(EngineeringStage):
    """Finalize the algorithm, complexity, and data structures per question."""

    name = "algorithm"

    def run(self, context: StageContext) -> None:
        acquisition_records = context.artifacts.get("acquisition_records") or []
        intent_raw = context.artifacts.get("intent")
        intent: IntentObject | None = intent_raw if isinstance(intent_raw, IntentObject) else None
        blueprint = context.artifacts.get("blueprint") or {}

        topics = (intent.topics if intent and intent.topics else None) or ["Algorithms"]
        difficulty = (
            intent.difficulty if intent and intent.difficulty and intent.difficulty != "Unknown" else "MEDIUM"
        )
        count = intent.questionCount if intent and intent.questionCount > 0 else len(topics)
        question_plan = plan_entries(blueprint)
        if question_plan:
            count = max(count, len(question_plan))

        selections: list[dict[str, Any]] = []
        for i in range(count):
            entry = entry_for(blueprint, i)
            topic = entry.get("primaryTopic") or (topics[i % len(topics)] if topics else "Algorithms")
            difficulty = normalize_difficulty(entry.get("difficulty"), difficulty)
            acquisition = acquisition_records[i] if i < len(acquisition_records) else None
            insights_dict: dict[str, Any] = {}
            if acquisition is not None:
                insights = getattr(acquisition, "insights", None)
                if insights is not None and hasattr(insights, "model_dump"):
                    insights_dict = insights.model_dump()

            algorithm = insights_dict.get("algorithm") or "Greedy scan"
            complexity = (
                insights_dict.get("complexity")
                or entry.get("expectedComplexity")
                or "O(N)"
            )
            data_structures = _infer_data_structures(algorithm)

            selections.append({
                "algorithm": algorithm,
                "complexity": complexity,
                "dataStructures": data_structures,
                "approach": f"Solve using {algorithm}; process input once and produce the required output.",
                "topic": topic,
                "difficulty": difficulty,
                "finalized": True,
            })

        context.artifacts["algorithms"] = selections


def _infer_data_structures(algorithm: str) -> list[str]:
    lowered = algorithm.lower()
    if "hash" in lowered or "table" in lowered:
        return ["Hash Table"]
    if "binary search" in lowered:
        return ["Array"]
    if "depth-first" in lowered or "breadth-first" in lowered or "dijkstra" in lowered:
        return ["Graph", "Queue/Stack"]
    if "dynamic" in lowered or "memo" in lowered:
        return ["Array", "Memoization Table"]
    if "sliding window" in lowered or "two pointer" in lowered:
        return ["Array"]
    if "sort" in lowered:
        return ["Array"]
    if "backtrack" in lowered or "recursion" in lowered:
        return ["Recursion Call Stack"]
    return ["Array"]
