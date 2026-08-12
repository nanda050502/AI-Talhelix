"""Tests for reference solution engineering integrity.

P0: a question whose problem is not in the deterministic archetype pool must
never receive a silently-substituted generic reference marked as verified.
"""

from __future__ import annotations

from src.engineering.stages.base import StageContext
from src.engineering.stages.reference import (
    ReferenceSolutionStage,
    _build_reference_for,
)
from src.providers import MockProvider


def _unknown_question() -> dict:
    """A binary-search flavored question the sum archetype cannot solve."""
    return {
        "question_title": "Binary Search Index Finder",
        "question_difficulty": "MEDIUM",
        "question_marks": 50,
        "description": "Given a sorted array and a target, return the index of the target.",
        "input_format": "First line contains N and Target. Next line contains N integers.",
        "output_format": "The index of the target or -1.",
        "constraints": ["1 <= N <= 10^5"],
        "examples": [
            {
                "input": "5 3\n1 2 3 4 5",
                "output": "2",
                "explanation": "3 is at index 2.",
            }
        ],
        "test_cases": [],
    }


def test_reference_for_unknown_problem_is_not_silently_sum() -> None:
    assert _build_reference_for("Binary Search Index Finder") == ""


def test_reference_stage_does_not_mark_unknown_problem_verified() -> None:
    from src.prompts import PromptRegistry

    registry = PromptRegistry("context/prompts")
    registry.discover()
    stage = ReferenceSolutionStage(MockProvider(), registry)

    question = _unknown_question()
    context = StageContext(variables={"request": "Build a binary search assessment."})
    context.artifacts["questions"] = [question]
    context.artifacts["question"] = question

    stage.run(context)

    ref = question["reference_solution"]
    # The mock provider's generic branch returns a sum-shaped candidate, which
    # cannot pass the binary-search example. Honest outcome: unverified, never
    # a silent verified substitution.
    assert ref["verified"] is False


def test_reference_stage_verifies_against_examples() -> None:
    from src.engineering.stages.reference import _build_sum_reference, verify_reference

    # The sum reference must NOT pass the binary-search example.
    binary = _unknown_question()
    examples = binary["examples"]
    samples = [
        {
            "input": str(ex["input"]),
            "expected_output": str(ex.get("output") or ex.get("expected_output", "")),
            "is_sample": True,
        }
        for ex in examples
    ]
    assert verify_reference(_build_sum_reference(), samples) is False


def test_verify_reference_never_passes_with_zero_cases() -> None:
    """A reference must never be marked verified against an empty test suite."""
    from src.engineering.stages.reference import verify_reference

    assert verify_reference("def solution(data):\n    return sum(data)", []) is False
