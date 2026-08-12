"""Question acquisition stage.

Owns exactly one artifact: the per-question ``AcquisitionRecord`` list. This is
the entry point for every question — it resolves the acquisition mode and
produces engineering insights before any generation stage runs.
"""

from __future__ import annotations

from src.engineering.contracts import AcquisitionRecord
from src.engineering.stages.acquire.engine import AcquisitionEngine
from src.engineering.stages.base import EngineeringStage, StageContext
from src.engineering.stages.plan import entry_for, normalize_difficulty, plan_entries
from src.generators.contracts import IntentObject


class AcquisitionStage(EngineeringStage):
    """Determine acquisition strategy and gather engineering insights."""

    name = "acquisition"

    def __init__(self, *args, mode: str | None = None, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._engine = AcquisitionEngine()
        self._explicit_mode = mode

    def run(self, context: StageContext) -> None:
        request = context.variables.get("request", "")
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

        records: list[AcquisitionRecord] = []
        for i in range(count):
            entry = entry_for(blueprint, i)
            topic = entry.get("primaryTopic") or (topics[i % len(topics)] if topics else "Algorithms")
            diff = normalize_difficulty(entry.get("difficulty"), difficulty)
            mode = self._engine.decide_mode(request, self._explicit_mode)
            records.append(self._engine.acquire(topic, diff, mode, request))

        context.artifacts["acquisition_records"] = records
        context.artifacts["acquisition_mode"] = records[0].mode if records else "hybrid"
