"""Unit tests for domain model entities."""

from __future__ import annotations

import pytest

from src.core.constants import (
    EntityStatus,
    Language,
    QuestionDifficulty,
    TestCaseCategory,
    TestCaseVisibility,
)
from src.models import (
    Assessment,
    AssessmentBlueprint,
    Organization,
    Question,
    StarterCode,
    User,
)
from src.models.testcase import TestCase as TestCaseModel


def test_assessment_creation() -> None:
    assessment = Assessment(title="Arrays", duration_minutes=60, passing_score=70)
    assert assessment.title == "Arrays"
    assert assessment.duration_minutes == 60
    assert assessment.passing_score == 70
    assert assessment.status == EntityStatus.DRAFT
    assert assessment.questions == []


def test_assessment_requires_title() -> None:
    with pytest.raises(ValueError):
        Assessment(title="", duration_minutes=60)


def test_assessment_rejects_invalid_duration() -> None:
    with pytest.raises(ValueError):
        Assessment(title="X", duration_minutes=0)


def test_assessment_rejects_passing_score_above_100() -> None:
    with pytest.raises(ValueError):
        Assessment(title="X", duration_minutes=30, passing_score=150)


def test_assessment_with_questions() -> None:
    question = Question(
        title="Two Sum",
        description="Find two numbers summing to target.",
        difficulty=QuestionDifficulty.EASY,
        marks=10,
    )
    assessment = Assessment(title="Coding", duration_minutes=90)
    assessment.questions.append(question)
    assert len(assessment.questions) == 1


def test_question_contains_starter_code() -> None:
    question = Question(
        title="FizzBuzz",
        description="Print numbers with fizz/buzz substitutions.",
    )
    question.starter_codes.append(
        StarterCode(language=Language.PYTHON, code="def solve():\n    pass")
    )
    assert len(question.starter_codes) == 1


def test_testcase_fields() -> None:
    tc = TestCaseModel(
        input="5",
        expected_output="25",
        category=TestCaseCategory.BOUNDARY,
        visibility=TestCaseVisibility.HIDDEN,
    )
    assert tc.is_sample is False
    assert tc.weight == 1.0


def test_blueprint_defaults() -> None:
    bp = AssessmentBlueprint()
    assert bp.estimated_question_count == 0
    assert bp.language_support == []


def test_organization_and_user() -> None:
    org = Organization(name="Tech Institute", slug="tech-institute")
    user = User(name="Ada", email="ada@example.com")
    assert org.status == EntityStatus.ACTIVE
    assert user.status == EntityStatus.ACTIVE
