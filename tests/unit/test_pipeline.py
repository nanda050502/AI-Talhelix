"""Tests for the generation pipeline."""

from __future__ import annotations

from src.orchestrator import GenerationPipeline
from src.prompts import PromptRegistry
from src.providers import MockProvider


def _pipeline() -> GenerationPipeline:
    registry = PromptRegistry("context/prompts")
    registry.discover()
    return GenerationPipeline(provider=MockProvider(), registry=registry)


def test_pipeline_returns_result() -> None:
    result = _pipeline().generate("Create a Python assessment.")
    assert result is not None
    assert result.package is not None
    assert result.package["assessment_title"]


def test_pipeline_builds_package_and_validation() -> None:
    result = _pipeline().generate("Create a Python assessment.", request_id="r1")
    assert result.validation is not None
    assert "status" in result.validation


def test_pipeline_assemble_fallback_title() -> None:
    pipeline = _pipeline()
    result = pipeline.generate("Create a coding assessment.")
    assert result.package["assessment_title"] != ""


def test_pipeline_result_serialization() -> None:
    from src.orchestrator import PipelineResult

    res = PipelineResult(True, {"assessment_title": "x"}, {"status": "APPROVED"})
    data = res.as_dict()
    assert data["success"] is True
    assert data["package"]["assessment_title"] == "x"


def test_pipeline_generates_requested_question_count() -> None:
    result = _pipeline().generate("Create a 3-question Python assessment on Trees, Graphs, and Hash Tables.")
    assert result.success is True
    assert len(result.package["questions"]) == 3


def test_pipeline_achieves_high_quality_score() -> None:
    result = _pipeline().generate("Create a 2-question assessment on QuickSort and Binary Search.")
    assert result.validation["status"] == "APPROVED"
    assert result.validation["overall_score"] >= 95.0

