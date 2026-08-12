"""Validation gate stage.

Owns exactly one artifact: the validated package plus its validation outcome.
Runs the deterministic v1 quality gate (schema + consistency + executability)
and triggers the repair stage when the package fails the approval threshold.
"""

from __future__ import annotations

from src.engineering.stages.base import EngineeringStage, StageContext
from src.engineering.stages.repair import RepairStage
from src.validators import validate_assessment


class ValidationStage(EngineeringStage):
    """Final quality gate for an assembled package."""

    name = "validation"

    def run(self, context: StageContext) -> None:
        package = context.artifacts.get("package")
        if not isinstance(package, dict):
            context.artifacts["validation"] = {
                "status": "REJECTED",
                "overall_score": 0.0,
                "critical_errors": ["No package to validate."],
                "major_errors": [],
                "minor_suggestions": [],
            }
            return

        validation = validate_assessment(package)
        if not validation.approved or validation.overall_score < 95.0:
            RepairStage(self._provider, self._registry, self._settings).run(context)
            repaired = context.artifacts.get("package")
            package = repaired if isinstance(repaired, dict) else package
            validation = validate_assessment(package)

        context.artifacts["validation"] = validation.as_dict()
