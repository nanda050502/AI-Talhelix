"""Schema validator for platform-compatible assessment JSON.

Implements the schema phase of ASSESSMENT_VALIDATOR.md: verifies root and
question field presence, types, and supported languages. Purely deterministic.
"""

from __future__ import annotations

from typing import Any

_REQUIRED_ROOT = (
    "assessment_title",
    "assessment_description",
    "duration_minutes",
    "passing_score",
    "seb_enabled",
    "questions",
)

_REQUIRED_QUESTION = (
    "question_title",
    "question_difficulty",
    "question_marks",
    "question_tags",
    "description",
    "input_format",
    "output_format",
    "constraints",
    "examples",
    "starter_codes",
    "test_cases",
    "time_limit_ms",
    "memory_limit_kb",
    "max_submissions",
)

_SUPPORTED_LANGUAGES = ("python", "java", "cpp", "javascript", "go", "rust", "csharp", "kotlin")


class SchemaResult:
    """Outcome of schema validation."""

    def __init__(self, valid: bool, errors: list[str]) -> None:
        self.valid = valid
        self.errors = errors

    def __bool__(self) -> bool:
        return self.valid


def _placeholders() -> tuple[str, ...]:
    return ("TODO", "FIXME", "lorem ipsum", "sample text", "mock", "placeholder")


def validate_schema(data: Any) -> SchemaResult:
    """Validate an assessment document against the platform schema."""
    errors: list[str] = []

    if not isinstance(data, dict):
        return SchemaResult(False, ["payload must be a JSON object"])

    for field in _REQUIRED_ROOT:
        if field not in data:
            errors.append(f"missing root field: {field}")

    if "assessment_title" in data and len(str(data["assessment_title"])) > 150:
        errors.append("assessment_title exceeds 150 characters")

    if "duration_minutes" in data and not isinstance(data["duration_minutes"], int):
        errors.append("duration_minutes must be an integer")
    elif "duration_minutes" in data and data["duration_minutes"] <= 0:
        errors.append("duration_minutes must be greater than zero")

    if "passing_score" in data and not (0 <= data["passing_score"] <= 100):
        errors.append("passing_score must be between 0 and 100")

    questions = data.get("questions", [])
    if not isinstance(questions, list):
        errors.append("questions must be an array")
        questions = []

    for index, question in enumerate(questions):
        if not isinstance(question, dict):
            errors.append(f"questions[{index}] is not an object")
            continue
        for field in _REQUIRED_QUESTION:
            if field not in question:
                errors.append(f"questions[{index}] missing field: {field}")

        for starter in question.get("starter_codes", []) or []:
            if isinstance(starter, dict) and "language" in starter:
                if str(starter["language"]).lower() not in _SUPPORTED_LANGUAGES:
                    errors.append(
                        f"questions[{index}] unsupported language: {starter['language']}"
                    )

    return SchemaResult(valid=not errors, errors=errors)


def _contains_placeholder(value: Any) -> tuple[bool, str]:
    if not isinstance(value, str):
        return False, ""
    lowered = value.lower()
    for token in _placeholders():
        if token in lowered:
            return True, token
    return False, ""
