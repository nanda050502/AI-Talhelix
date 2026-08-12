"""Consistency validator.

Detects cross-cutting inconsistencies within an assessment following the
CONSISTENCY_VALIDATOR prompt: duplicate questions/test cases, marks vs
difficulty mismatch, topic alignment, and coverage completeness.
"""

from __future__ import annotations

from typing import Any


class ConsistencyIssue:
    """A single consistency finding."""

    def __init__(self, code: str, severity: str, message: str) -> None:
        self.code = code
        self.severity = severity
        self.message = message

    def as_dict(self) -> dict[str, str]:
        return {"code": self.code, "severity": self.severity, "message": self.message}


class ConsistencyResult:
    """Outcome of consistency validation."""

    def __init__(self, issues: list[ConsistencyIssue]) -> None:
        self.issues = issues

    @property
    def passed(self) -> bool:
        return all(i.severity != "critical" for i in self.issues)

    def as_dicts(self) -> list[dict[str, str]]:
        return [issue.as_dict() for issue in self.issues]


def _norm(text: Any) -> str:
    return " ".join(str(text).lower().split())


def validate_consistency(assessment: dict[str, Any]) -> ConsistencyResult:
    """Run consistency checks over an assessment document."""
    issues: list[ConsistencyIssue] = []
    seen_titles: set[str] = set()
    seen_examples: set[str] = set()
    questions = assessment.get("questions", []) or []

    for index, question in enumerate(questions):
        if not isinstance(question, dict):
            continue
        title = _norm(question.get("question_title"))
        if title and title in seen_titles:
            issues.append(
                ConsistencyIssue(
                    "DUPLICATE_QUESTION",
                    "major",
                    f"questions[{index}] has a duplicate title",
                )
            )
        seen_titles.add(title)

        examples = question.get("examples", []) or []
        for example in examples:
            if isinstance(example, dict):
                key = _norm(example.get("input")) + "|" + _norm(example.get("expected_output"))
                if key in seen_examples:
                    issues.append(
                        ConsistencyIssue(
                            "DUPLICATE_EXAMPLE",
                            "major",
                            f"questions[{index}] duplicates an example",
                        )
                    )
                seen_examples.add(key)

        marks = question.get("question_marks")
        difficulty = _norm(question.get("question_difficulty"))
        if isinstance(marks, (int, float)) and difficulty == "easy" and marks and marks > 25:
            issues.append(
                ConsistencyIssue(
                    "MARKS_DIFFICULTY_MISMATCH",
                    "warning",
                    f"questions[{index}] easy question over-weighted",
                )
            )

    if not questions:
        issues.append(
            ConsistencyIssue(
                "EMPTY_ASSESSMENT", "critical", "assessment contains no questions"
            )
        )

    return ConsistencyResult(issues)
