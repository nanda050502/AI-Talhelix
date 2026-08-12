"""Assessment Planner (Layer 1).

Transforms validated intent into an executable question plan: it distributes
the requested topics, difficulty, and marks across a per-question blueprint
and fills the time, difficulty, and evaluation plans. Deterministic and
offline-capable — the planner never invokes a provider, so a runnable blueprint
exists before any generation begins.
"""

from __future__ import annotations

from typing import Any

from src.generators.contracts import (
    AssessmentBlueprint,
    IntentObject,
    QuestionPlan,
)

_DIFFICULTY_SOLVE_MINUTES = {"EASY": 8, "MEDIUM": 12, "HARD": 18}
_MARKS_SPLIT = {"EASY": 20, "MEDIUM": 30, "HARD": 50}


class AssessmentPlanner:
    """Produce an ``AssessmentBlueprint`` question plan from an intent."""

    def plan(self, intent: IntentObject | None = None) -> AssessmentBlueprint:
        """Build the blueprint, distributing questions across topics.

        When the intent carries no topics or count, a single default question
        on the primary topic is planned so the pipeline always has something to
        author.
        """
        intent = intent or IntentObject()
        topics = [t for t in (intent.topics or []) if t] or ["Algorithms"]
        count = max(intent.questionCount, 1)
        difficulty = self._difficulty(intent.difficulty)
        marks_budget = self._marks_budget(intent.constraints)

        question_plan: list[QuestionPlan] = []
        for index in range(count):
            topic = topics[index % len(topics)]
            question_difficulty = self._rotate_difficulty(difficulty, index)
            marks = marks_budget // count
            question_plan.append(
                QuestionPlan(
                    questionId=f"Q{index + 1}",
                    purpose=f"Assess {topic} problem-solving.",
                    difficulty=question_difficulty,
                    primaryTopic=topic,
                    secondaryTopics=[],
                    learningObjective=f"Demonstrate a correct, efficient {topic} solution.",
                    estimatedSolveTime=_DIFFICULTY_SOLVE_MINUTES.get(question_difficulty, 10),
                    marks=float(marks),
                    expectedComplexity=self._expected_complexity(question_difficulty),
                    generatorNotes=f"Author an original {topic} question at {question_difficulty}.",
                    validationNotes="Verify the reference passes all examples before release.",
                )
            )

        return AssessmentBlueprint(
            assessment={
                "title": intent.assessmentTitle or "Coding Assessment",
                "type": intent.assessmentType or "Coding",
                "audience": intent.audience or "",
            },
            sections=[],
            questionPlan=question_plan,
            timePlan={
                "totalMinutes": max(intent.durationMinutes, sum(q.estimatedSolveTime for q in question_plan)),
                "perQuestionMinutes": [q.estimatedSolveTime for q in question_plan],
            },
            difficultyPlan={
                "requested": difficulty,
                "distribution": [q.difficulty for q in question_plan],
            },
            evaluationPlan={
                "marksBudget": marks_budget,
                "marksPerQuestion": [q.marks for q in question_plan],
                "passingScore": self._passing_score(intent.constraints),
            },
            generationDirectives=[
                "Never copy a problem statement; author original wording.",
                "Every reference solution must pass its examples before release.",
                "Ground questions in the resolved educational knowledge package.",
            ],
        )

    @staticmethod
    def _difficulty(raw: str) -> str:
        value = str(raw or "MEDIUM").upper()
        return value if value in ("EASY", "MEDIUM", "HARD") else "MEDIUM"

    @staticmethod
    def _rotate_difficulty(base: str, index: int) -> str:
        order = ("EASY", "MEDIUM", "HARD")
        return order[(order.index(base) + index) % len(order)]

    @staticmethod
    def _expected_complexity(difficulty: str) -> str:
        return {
            "EASY": "O(N)",
            "MEDIUM": "O(N log N)",
            "HARD": "O(N^2) or better",
        }.get(difficulty, "O(N log N)")

    @staticmethod
    def _marks_budget(constraints: dict[str, Any]) -> int:
        raw = (constraints or {}).get("marks") or (constraints or {}).get("totalMarks")
        if raw is None:
            return 100
        try:
            budget = int(raw)
        except (TypeError, ValueError):
            budget = 100
        return budget if 1 <= budget <= 1000 else 100

    @staticmethod
    def _passing_score(constraints: dict[str, Any]) -> int:
        raw = (constraints or {}).get("passing_score")
        if raw is None:
            return 60
        try:
            score = int(raw)
        except (TypeError, ValueError):
            score = 60
        return score if 0 <= score <= 100 else 60
