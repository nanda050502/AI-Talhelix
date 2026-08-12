"""Intent acquisition stage.

Owns exactly one artifact: a normalized ``IntentObject``. Runs the LLM intent
analyzer first, then falls back to deterministic request heuristics when the
provider fails or returns an incomplete result.
"""

from __future__ import annotations

from src.engineering.stages.base import EngineeringStage, StageContext
from src.engineering.stages.extractors import (
    extract_difficulty,
    extract_languages,
    extract_question_count,
    extract_title_from_request,
    extract_topics,
)
from src.generators import IntentAnalyzerAgent
from src.generators.contracts import IntentObject


class IntentStage(EngineeringStage):
    """Intent analysis with deterministic fallback + enrichment."""

    name = "intent"

    def run(self, context: StageContext) -> None:
        request = context.variables.get("request", "")
        try:
            intent = IntentAnalyzerAgent(self._provider, self._registry).run(context)
        except Exception:
            intent = self._fallback_intent(request)
        intent = self._enrich_intent(intent, request)
        context.artifacts["intent"] = intent

    def _fallback_intent(self, request: str) -> IntentObject:
        """Construct a safe default intent object when the provider fails."""
        return IntentObject(
            purpose=f"Assessment generated from request: {request[:100]}",
            assessmentTitle=extract_title_from_request(request),
            questionCount=extract_question_count(request),
            difficulty=extract_difficulty(request),
            languages=extract_languages(request),
            topics=extract_topics(request),
        )

    def _enrich_intent(self, intent: IntentObject, request: str) -> IntentObject:
        """Fill in missing intent attributes from request heuristics."""
        if not intent.assessmentTitle or intent.assessmentTitle == "Unknown":
            intent.assessmentTitle = extract_title_from_request(request)
        req_count = extract_question_count(request)
        if req_count > 0:
            intent.questionCount = req_count
        elif intent.questionCount <= 0:
            intent.questionCount = 2
        if not intent.languages:
            intent.languages = extract_languages(request)
        if not intent.topics:
            intent.topics = extract_topics(request)
        if not intent.difficulty or intent.difficulty == "Unknown":
            intent.difficulty = extract_difficulty(request)
        return intent
