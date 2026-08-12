"""Blueprint planning stage.

Owns exactly one artifact: an ``AssessmentBlueprint`` describing the question
plan, difficulty distribution, and marks allocation. Best-effort: failures
leave an empty blueprint and the question stage falls back to intent.
"""

from __future__ import annotations

from src.engineering.stages.base import EngineeringStage, StageContext
from src.generators import AssessmentPlannerAgent
from src.generators.contracts import IntentObject


class PlannerStage(EngineeringStage):
    """Transform validated intent into an executable blueprint."""

    name = "planning"

    def run(self, context: StageContext) -> None:
        request = context.variables.get("request", "")
        intent_raw = context.artifacts.get("intent")
        intent: IntentObject | None = intent_raw if isinstance(intent_raw, IntentObject) else None
        try:
            planner_context = context.with_variables(
                request=request,
                intent=intent.model_dump() if intent else {},
                purpose=intent.purpose if intent else "",
                difficulty=intent.difficulty if intent else "",
                languages=", ".join(intent.languages) if intent and intent.languages else "python",
                topics=", ".join(intent.topics) if intent and intent.topics else "Coding",
                questionCount=intent.questionCount if intent else 0,
            )
            blueprint = AssessmentPlannerAgent(self._provider, self._registry).run(planner_context)
            context.artifacts["blueprint"] = blueprint.model_dump()
        except Exception:
            context.artifacts["blueprint"] = {}
