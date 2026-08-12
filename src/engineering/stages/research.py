"""Problem research stage.

Owns exactly one artifact: the resolved ``problem_profiles`` per planned
question. This is the "websearch" role in the three-model loop — it resolves the
referenced problem (LeetCode id, title, or topic) into a faithful profile
(statement, I/O contract, constraints, examples) before any question is
authored. Offline it consults the curated problem library; with a live provider
it asks the websearch-capable model.

When a known problem is resolved, the intent is normalized to that single
problem so every downstream stage (acquisition, algorithm, questions, reference,
tests) operates on the faithful profile rather than generic content.
"""

from __future__ import annotations

from typing import Any

from src.engineering.stages.base import EngineeringStage, StageContext
from src.generators import IntentObject
from src.generators.research import ProblemResearcherAgent


class ResearchStage(EngineeringStage):
    """Resolve the referenced problem into a faithful profile per question."""

    name = "research"

    def run(self, context: StageContext) -> None:
        request = context.variables.get("request", "")
        intent_raw = context.artifacts.get("intent")
        intent: IntentObject | None = intent_raw if isinstance(intent_raw, IntentObject) else None

        profile = ProblemResearcherAgent.from_request(request)
        if profile is None:
            try:
                agent_data = ProblemResearcherAgent(self._provider, self._registry).run(context)
                profile = ProblemResearcherAgent.profile(agent_data)
            except Exception:
                profile = None

        if profile is not None and not (profile.get("id") and profile.get("slug")):
            profile = None

        profiles: list[dict[str, Any] | None] = []
        if profile:
            profiles = [profile]
            if intent is not None:
                intent.questionCount = 1
                intent.assessmentTitle = profile.get("title") or intent.assessmentTitle
                intent.topics = profile.get("topics") or intent.topics
                difficulty = profile.get("difficulty")
                if difficulty:
                    intent.difficulty = difficulty
            blueprint = context.artifacts.get("blueprint")
            if isinstance(blueprint, dict):
                blueprint["questionPlan"] = [
                    {
                        "questionId": "Q1",
                        "purpose": f"Solve the referenced problem: {profile.get('title', '')}",
                        "difficulty": profile.get("difficulty") or "MEDIUM",
                        "primaryTopic": (profile.get("topics") or ["Algorithms"])[0],
                        "marks": 100.0,
                    }
                ]
                context.artifacts["blueprint"] = blueprint

        context.artifacts["problem_profiles"] = profiles
