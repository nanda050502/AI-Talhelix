"""Assembly stage.

Owns exactly one artifact: the assembled platform-compatible assessment JSON.
Delegates to the v1 ``AssessmentJsonBuilder`` and applies deterministic
metadata back-fill.
"""

from __future__ import annotations

from src.engineering.stages.base import EngineeringStage, StageContext
from src.generators import AssessmentJsonBuilder


class AssemblyStage(EngineeringStage):
    """Build the final platform-compatible assessment JSON."""

    name = "assembly"

    def run(self, context: StageContext) -> None:
        metadata = context.artifacts.get("metadata") or {}
        questions = context.artifacts.get("questions", [])
        builder = AssessmentJsonBuilder(self._provider, self._registry)
        package = builder.run(
            context.with_variables(
                assessment_title=metadata.get("assessment_title", ""),
                assessment_description=metadata.get("assessment_description", ""),
                duration_minutes=metadata.get("duration_minutes", 60),
                passing_score=metadata.get("passing_score", 60),
                seb_enabled=metadata.get("seb_enabled", False),
                questions=questions,
            )
        )
        data = package.model_dump()
        if not data.get("assessment_title"):
            data["assessment_title"] = metadata.get("assessment_title") or "Coding Assessment"
        if not data.get("assessment_description"):
            data["assessment_description"] = metadata.get("assessment_description") or "A generative coding assessment."
        if data.get("duration_minutes", 0) <= 0:
            data["duration_minutes"] = metadata.get("duration_minutes") or 60
        if data.get("passing_score", 0) <= 0:
            data["passing_score"] = metadata.get("passing_score") or 60
        context.artifacts["package"] = data
