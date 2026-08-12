"""V2 engineering validator.

Extends the v1 assessment validator with engineering-layout awareness: it
scores hidden-test coverage and stress-test verification, and requires a
per-question reference solution plus a non-empty category matrix for approval.

The v1 validator (``assessment.py``) remains the platform-compatibility gate;
this module is the V2 engineering gate layered on top.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.engineering.contracts import EngineeringPackage
from src.validators.assessment import validate_assessment

_V2_APPROVAL_THRESHOLD = 90.0


@dataclass
class EngineeringValidationOutcome:
    """Structured result of V2 engineering validation."""

    status: str = "REJECTED"
    overall_score: float = 0.0
    v1_score: float = 0.0
    critical_errors: list[str] = field(default_factory=list)
    major_errors: list[str] = field(default_factory=list)
    minor_suggestions: list[str] = field(default_factory=list)
    category_scores: dict[str, float] = field(default_factory=dict)

    @property
    def approved(self) -> bool:
        return (
            self.status == "APPROVED"
            and self.overall_score >= _V2_APPROVAL_THRESHOLD
            and not self.critical_errors
        )

    def as_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "overall_score": round(self.overall_score, 2),
            "v1_score": round(self.v1_score, 2),
            "critical_errors": self.critical_errors,
            "major_errors": self.major_errors,
            "minor_suggestions": self.minor_suggestions,
            "category_scores": {k: round(v, 2) for k, v in self.category_scores.items()},
        }


def validate_engineering_package(package: EngineeringPackage) -> EngineeringValidationOutcome:
    """Validate a full engineering package (assessment + engineering artifacts)."""
    critical: list[str] = []
    major: list[str] = []
    minor: list[str] = []

    v1 = validate_assessment(package.assessment)
    critical.extend(v1.critical_errors)
    major.extend(v1.major_errors)
    minor.extend(v1.minor_suggestions)

    reference_score = _score_references(package, critical, major)
    hidden_score = _score_hidden_tests(package, critical, major)
    stress_score = _score_stress_reports(package, critical, major)

    scores = {
        "v1_platform": v1.overall_score,
        "reference_solutions": reference_score,
        "hidden_tests": hidden_score,
        "stress_tests": stress_score,
    }
    overall = sum(scores.values()) / len(scores) if scores else 0.0
    status = "APPROVED" if (overall >= _V2_APPROVAL_THRESHOLD and not critical) else "REJECTED"

    return EngineeringValidationOutcome(
        status=status,
        overall_score=overall,
        v1_score=v1.overall_score,
        critical_errors=critical,
        major_errors=major,
        minor_suggestions=minor,
        category_scores=scores,
    )


def _score_references(
    package: EngineeringPackage,
    critical: list[str],
    major: list[str],
) -> float:
    refs = package.referenceSolutions or []
    questions = package.assessment.get("questions", []) or []
    if not questions:
        critical.append("V2: no questions present for reference-solution validation")
        return 0.0
    if len(refs) != len(questions):
        critical.append("V2: reference solution count does not match question count")
        return 0.0

    unverified = [i for i, r in enumerate(refs) if not r.verified]
    if unverified:
        critical.append(f"V2: unverified reference solutions for questions {unverified}")
        return 0.0

    empty = [i for i, r in enumerate(refs) if not r.code.strip()]
    if empty:
        major.append(f"V2: empty reference solutions for questions {empty}")
        return 60.0
    return 100.0


def _score_hidden_tests(
    package: EngineeringPackage,
    critical: list[str],
    major: list[str],
) -> float:
    questions = package.assessment.get("questions", []) or []
    matrix = package.hiddenTestCases or []
    if not questions:
        critical.append("V2: no questions for hidden-test validation")
        return 0.0
    if len(matrix) != len(questions):
        critical.append("V2: hidden-test matrix count does not match question count")
        return 0.0

    total_categories = sum(len(specs) for specs in matrix)
    if total_categories == 0:
        major.append("V2: no hidden tests engineered for any question")
        return 0.0

    per_question = [len(specs) for specs in matrix]
    if any(count == 0 for count in per_question):
        major.append("V2: at least one question has no hidden tests")
        return 60.0

    missing_output = sum(
        1
        for specs in matrix
        for s in specs
        if not s.expectedOutput or not s.explanation
    )
    if missing_output:
        major.append(f"V2: {missing_output} hidden tests missing expected output or explanation")
        return 70.0
    return 100.0


def _score_stress_reports(
    package: EngineeringPackage,
    critical: list[str],
    major: list[str],
) -> float:
    reports = package.stressTestReports or []
    questions = package.assessment.get("questions", []) or []
    if not questions:
        return 0.0
    if len(reports) != len(questions):
        major.append("V2: stress report count does not match question count")
        return 50.0
    failed = sum(1 for r in reports if r.failed > 0)
    if failed:
        critical.append(f"V2: {failed} stress reports contain failing rounds")
        return 0.0
    if any(not r.passed_all for r in reports):
        major.append("V2: some stress reports did not fully pass")
        return 60.0
    return 100.0
