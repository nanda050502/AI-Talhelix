"""Tests for the Educational Knowledge Builder and its verification gate.

P0: a profile is only ever marked ``verified`` when its reference solution
actually passes every example in the execution sandbox — never by
construction, and never against an empty example suite.
"""

from __future__ import annotations

from src.knowledge.base import EducationalKnowledgeProfile
from src.research.knowledge_builder import KnowledgeBuilder

LC236_REQUEST = (
    "Generate a coding assessment for LeetCode problem 236: "
    "Lowest Common Ancestor of a Binary Tree."
)


def test_build_referenced_problem_is_verified() -> None:
    builder = KnowledgeBuilder()
    profile = builder.build(request=LC236_REQUEST)
    assert profile.platform == "leetcode"
    assert profile.source == "leetcode:236"
    assert profile.verified is True
    assert profile.editorial
    assert profile.learningObjectives


def test_build_referenced_problem_retains_no_statement_wording() -> None:
    builder = KnowledgeBuilder()
    profile = builder.build(request=LC236_REQUEST)
    # The external statement ("Given a binary tree, find the lowest common
    # ancestor ...") must never leak into the authored package.
    assert "find the lowest common ancestor" not in profile.editorial.lower()
    assert "Given a binary tree" not in profile.title


def test_build_unknown_topic_falls_back_to_concept_unverified() -> None:
    builder = KnowledgeBuilder()
    profile = builder.build(request="", topic="Sorting", difficulty="MEDIUM")
    assert profile.platform == "concept"
    assert profile.source == "concept:sorting"
    # No reference exists offline for a generic topic -> never verified.
    assert profile.verified is False
    assert profile.algorithm


def test_build_unknown_request_degrades_to_concept() -> None:
    builder = KnowledgeBuilder()
    profile = builder.build(request="Create a question on Quantum Computing.")
    assert profile.platform == "concept"
    assert profile.verified is False


def test_verify_never_passes_with_empty_examples() -> None:
    profile = EducationalKnowledgeProfile(
        source="test:1",
        reference="def solution(data):\n    return data",
        examples=[],
    )
    assert KnowledgeBuilder.verify(profile) is False


def test_verify_never_passes_with_empty_reference() -> None:
    profile = EducationalKnowledgeProfile(
        source="test:1",
        reference="",
        examples=[{"input": "1", "expected_output": "1"}],
    )
    assert KnowledgeBuilder.verify(profile) is False


def test_verify_executes_and_rejects_wrong_reference() -> None:
    profile = EducationalKnowledgeProfile(
        source="test:1",
        reference="def solution(data):\n    return '1'",
        examples=[{"input": "2", "expected_output": "2"}],
    )
    assert KnowledgeBuilder.verify(profile) is False
