"""Administrative metadata stage.

Owns exactly one artifact: the assessment metadata dict (title, description,
duration, passing score, SEB flag). Deterministic request heuristics fill any
gaps left by the LLM metadata generator.
"""

from __future__ import annotations

from src.engineering.stages.base import EngineeringStage, StageContext
from src.engineering.stages.extractors import (
    extract_duration,
    extract_passing_score,
    extract_title_from_request,
)
from src.generators import MetadataGeneratorAgent
from src.generators.contracts import IntentObject


class MetadataStage(EngineeringStage):
    """Generate and normalize administrative assessment metadata."""

    name = "metadata"

    def run(self, context: StageContext) -> None:
        request = context.variables.get("request", "")
        intent_raw = context.artifacts.get("intent")
        intent: IntentObject | None = intent_raw if isinstance(intent_raw, IntentObject) else None

        try:
            meta_raw = MetadataGeneratorAgent(self._provider, self._registry).run(
                context.with_variables(intent=intent.model_dump() if intent else {})
            )
        except Exception:
            meta_raw = {}

        title = (
            meta_raw.get("assessmentName")
            or meta_raw.get("title")
            or (intent.assessmentTitle if intent and intent.assessmentTitle != "Unknown" else "")
            or extract_title_from_request(request)
        )
        desc = (
            meta_raw.get("description")
            or (intent.purpose if intent and intent.purpose else "")
            or f"Assessment for {title}: comprehensive coding problems and test cases."
        )
        duration = (
            meta_raw.get("durationMinutes")
            or (intent.durationMinutes if intent else 0)
            or extract_duration(request)
            or 60
        )
        passing = (
            meta_raw.get("passingScore")
            or getattr(intent, "passingScore", None)
            or extract_passing_score(request)
            or 70
        )
        seb = meta_raw.get("sebEnabled") or ("lockdown" in request.lower() or "seb" in request.lower())

        metadata = {
            "assessment_title": title,
            "assessment_description": desc,
            "duration_minutes": duration,
            "passing_score": passing,
            "seb_enabled": seb,
        }
        context.artifacts["metadata"] = metadata
        context.artifacts.update(metadata)
