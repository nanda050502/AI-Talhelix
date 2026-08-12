"""Assessment validator: final quality gate.

Combines schema and consistency validation and produces the approval decision
following ASSESSMENT_VALIDATOR.md: approve only when the overall score is >= 95
and there are no critical errors or missing fields.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.validators.consistency import validate_consistency
from src.validators.schema import validate_schema

_APPROVAL_THRESHOLD = 95.0


@dataclass
class ValidationOutcome:
    """Structured result of a full assessment validation."""

    status: str = "REJECTED"
    overall_score: float = 0.0
    critical_errors: list[str] = field(default_factory=list)
    major_errors: list[str] = field(default_factory=list)
    minor_suggestions: list[str] = field(default_factory=list)
    schema_valid: bool = False
    consistency_passed: bool = False

    @property
    def approved(self) -> bool:
        return (
            self.status == "APPROVED"
            and self.overall_score >= _APPROVAL_THRESHOLD
            and not self.critical_errors
        )

    def as_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "overall_score": round(self.overall_score, 2),
            "critical_errors": self.critical_errors,
            "major_errors": self.major_errors,
            "minor_suggestions": self.minor_suggestions,
        }


def validate_assessment(assessment: dict[str, Any]) -> ValidationOutcome:
    """Validate an assessment JSON and return the approval decision."""
    schema_result = validate_schema(assessment)
    consistency_result = validate_consistency(assessment)

    critical: list[str] = []
    major: list[str] = []
    minor: list[str] = []

    critical.extend(schema_result.errors)

    for issue in consistency_result.issues:
        message = f"[{issue.code}] {issue.message}"
        if issue.severity == "critical":
            critical.append(message)
        elif issue.severity == "major":
            major.append(message)
        else:
            minor.append(message)

    questions = assessment.get("questions", []) or []
    executability_score = 100.0
    for q in questions:
        if isinstance(q, dict):
            starters = q.get("starter_codes") or []
            for s in starters:
                if isinstance(s, dict) and s.get("language") == "python" and s.get("code"):
                    try:
                        compile(s["code"], "<string>", "exec")
                    except SyntaxError as exc:
                        executability_score -= 20.0
                        major.append(f"Syntax error in starter code: {exc}")

    category_scores = _score_categories(assessment, schema_result.valid, max(executability_score, 0.0))
    overall = sum(category_scores) / len(category_scores) if category_scores else 0.0

    status = "APPROVED" if (overall >= _APPROVAL_THRESHOLD and not critical) else "REJECTED"
    return ValidationOutcome(
        status=status,
        overall_score=overall,
        critical_errors=critical,
        major_errors=major,
        minor_suggestions=minor,
        schema_valid=schema_result.valid,
        consistency_passed=consistency_result.passed,
    )


def _score_categories(assessment: dict[str, Any], schema_valid: bool, executability_score: float = 100.0) -> list[float]:
    """Produce per-category 0-100 scores for the overall average."""
    scores = []
    questions = assessment.get("questions", []) or []

    scores.append(100.0 if schema_valid else 0.0)

    metadata_score = 100.0
    if not assessment.get("assessment_title"):
        metadata_score -= 30
    if not assessment.get("assessment_description"):
        metadata_score -= 20
    scores.append(max(metadata_score, 0.0))

    if not questions:
        scores.append(0.0)
    else:
        question_score = 100.0
        incomplete = sum(
            1
            for q in questions
            if not q.get("description") or not q.get("starter_codes") or not q.get("test_cases")
        )
        question_score -= (incomplete / len(questions)) * 100
        scores.append(max(question_score, 0.0))

    starter_score = 100.0 if all(q.get("starter_codes") for q in questions) else 0.0
    scores.append(starter_score)

    test_score = 100.0
    samples = sum(1 for q in questions if q.get("test_cases"))
    if samples < len(questions):
        test_score -= 20
    scores.append(max(test_score, 60.0))

    scores.append(executability_score)
    return scores
