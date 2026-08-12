"""Tests for the validator layer."""

from __future__ import annotations

from src.validators import (
    validate_assessment,
    validate_consistency,
    validate_schema,
)
from tests.fixtures.assessment import sample_assessment


def test_schema_valid_assessment() -> None:
    result = validate_schema(sample_assessment())
    assert result.valid is True
    assert result.errors == []


def test_schema_missing_root_field() -> None:
    data = sample_assessment()
    del data["seb_enabled"]
    result = validate_schema(data)
    assert result.valid is False
    assert any("seb_enabled" in e for e in result.errors)


def test_schema_missing_question_field() -> None:
    data = sample_assessment()
    del data["questions"][0]["input_format"]
    result = validate_schema(data)
    assert result.valid is False
    assert any("input_format" in e for e in result.errors)


def test_schema_rejects_bad_duration() -> None:
    data = sample_assessment()
    data["duration_minutes"] = -5
    result = validate_schema(data)
    assert result.valid is False


def test_consistency_duplicate_question() -> None:
    data = sample_assessment()
    data["questions"].append(data["questions"][0])
    result = validate_consistency(data)
    assert any(i.code == "DUPLICATE_QUESTION" for i in result.issues)


def test_consistency_empty_assessment() -> None:
    result = validate_consistency({"questions": []})
    issues = result.issues
    assert any(i.severity == "critical" for i in issues)


def test_assessment_approved() -> None:
    outcome = validate_assessment(sample_assessment())
    assert outcome.status == "APPROVED"
    assert outcome.approved is True
    assert outcome.overall_score >= 95


def test_assessment_rejected_on_missing_questions() -> None:
    data = sample_assessment()
    data["questions"] = []
    outcome = validate_assessment(data)
    assert outcome.status == "REJECTED"


def test_assessment_missing_starter_code_rejected() -> None:
    data = sample_assessment()
    del data["questions"][0]["starter_codes"]
    outcome = validate_assessment(data)
    assert outcome.schema_valid is False


def test_assessment_score_is_honest_average_no_phantom_category() -> None:
    """Score must reflect real categories only — no hardcoded ~95 phantom.

    Regression: ``_score_categories`` used to append a constant ``95.0`` to
    every score list, inflating the displayed quality score.
    """
    outcome = validate_assessment(sample_assessment())
    assert outcome.overall_score == 100.0

    degraded = sample_assessment()
    for q in degraded["questions"]:
        q["starter_codes"] = []
        q["test_cases"] = []
    low = validate_assessment(degraded)
    assert low.overall_score < 95.0
    assert low.approved is False


def test_executor_evaluates_python_code() -> None:
    from src.validators import evaluate_python_code

    code = "import sys\ndata = sys.stdin.read().split()\nif data: print(int(data[0]) + int(data[1]))\n"
    test_cases = [
        {"input": "5 10", "expected_output": "15", "is_sample": True},
        {"input": "100 200", "expected_output": "300", "is_sample": False},
    ]
    summary = evaluate_python_code(code, test_cases)
    assert summary.syntax_valid is True
    assert summary.passed_cases == 2
    assert summary.execution_score == 100.0

