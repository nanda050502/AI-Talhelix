"""Tests for the Question Acquisition Engine."""

from __future__ import annotations

from src.engineering.stages.acquire.engine import AcquisitionEngine
from src.engineering.stages.acquire.repositories import search_repositories


def _engine() -> AcquisitionEngine:
    return AcquisitionEngine()


def test_default_mode_is_hybrid() -> None:
    engine = _engine()
    assert engine.decide_mode("Create a coding assessment on Graphs.") == "hybrid"


def test_original_keyword_selects_original() -> None:
    engine = _engine()
    assert engine.decide_mode("Create an original question on Sorting.") == "original"


def test_search_keyword_selects_search() -> None:
    engine = _engine()
    assert engine.decide_mode("Search for a problem on Binary Search.") == "search"


def test_explicit_mode_overrides_keywords() -> None:
    engine = _engine()
    assert engine.decide_mode("original problem please", requested_mode="search") == "search"


def test_search_mode_extracts_insights() -> None:
    engine = _engine()
    record = engine.acquire("Sorting", "MEDIUM", mode="search")
    assert record.mode == "search"
    assert record.sourceRefs
    assert record.insights.algorithm
    assert record.insights.complexity
    assert record.insights.edgeCases


def test_search_mode_never_copies_statements() -> None:
    engine = _engine()
    record = engine.acquire("Graphs", "HARD", mode="search")
    assert record.sourceRefs
    for ref in record.sourceRefs:
        # Honest provenance: concept identifiers, never fabricated
        # platform references ("leetcode:...", "hackerrank:...").
        assert ref.startswith("concept:")
        assert "leetcode:" not in ref
        assert "hackerrank:" not in ref


def test_original_mode_has_no_references() -> None:
    engine = _engine()
    record = engine.acquire("Arrays", "EASY", mode="original")
    assert record.mode == "original"
    assert record.sourceRefs == []
    assert "Original" in record.rationale or "originality" in record.rationale.lower()


def test_hybrid_mode_combines_insights_with_originality() -> None:
    engine = _engine()
    record = engine.acquire("Dynamic Programming", "MEDIUM", mode="hybrid")
    assert record.mode == "hybrid"
    assert record.sourceRefs
    assert record.insights.algorithm
    assert "new, original problem" in record.rationale


def test_repository_search_returns_matches() -> None:
    matches = search_repositories("Binary Search", "MEDIUM")
    assert len(matches) >= 1
    first = matches[0]
    # The offline adapter is the internal concept knowledge base, never a
    # fabricated external platform claim.
    assert first.repository == "concept"
    assert first.insights.algorithm == "Binary Search"
    assert first.insights.complexity == "O(log N)"


def test_unknown_topic_falls_back_to_algorithms() -> None:
    engine = _engine()
    record = engine.acquire("Quantum Computing", "EASY", mode="hybrid")
    assert record.insights.algorithm  # falls back to a safe default concept


def test_pipeline_attaches_acquisition_records() -> None:
    from src.engineering import EngineeringPipeline
    from src.prompts import PromptRegistry
    from src.providers import MockProvider

    registry = PromptRegistry("context/prompts")
    registry.discover()
    pipeline = EngineeringPipeline(provider=MockProvider(), registry=registry)
    result = pipeline.generate("Create a 2-question assessment on Sorting.")
    assert result.success
    assert result.package is not None
    for question in result.package["questions"]:
        acquisition = question.get("acquisition")
        assert acquisition is not None
        assert acquisition["mode"] in ("search", "original", "hybrid")
