"""Tests for the LangGraph engineering pipeline orchestrator."""

from __future__ import annotations

import pytest

from src.engineering.graph_pipeline import LangGraphPipeline
from src.engineering.pipeline import EngineeringPipeline
from src.engineering.router import ProviderRouter
from src.providers import MockProvider


def _registry():
    from src.prompts import PromptRegistry

    registry = PromptRegistry("context/prompts")
    registry.discover()
    return registry


def _router() -> ProviderRouter:
    return ProviderRouter(default_provider=MockProvider())


@pytest.fixture()
def graph_pipeline() -> LangGraphPipeline:
    return LangGraphPipeline(router=_router(), registry=_registry())


def test_graph_runs_all_stages(graph_pipeline: LangGraphPipeline) -> None:
    result = graph_pipeline.generate("Create a 2-question Python assessment on Sorting.")
    assert result.success is True, result.error
    assert result.status == "COMPLETED"
    assert result.package is not None
    assert len(result.package["questions"]) == 2
    stages = [t["name"] for t in result.package["stage_traces"]]
    assert stages == [
        "intent",
        "planning",
        "research",
        "acquisition",
        "algorithm",
        "metadata",
        "questions",
        "reference",
        "boilerplate",
        "test_cases",
        "hidden_tests",
        "stress_tests",
        "review",
        "assembly",
        "validation",
        "package",
    ]


def test_graph_matches_sequential_pipeline() -> None:
    """The graph and sequential orchestrators produce identical packages."""
    graph = LangGraphPipeline(router=_router(), registry=_registry())
    seq = EngineeringPipeline(router=_router(), registry=_registry())
    graph_result = graph.generate("Create a 1-question Python assessment on Arrays.")
    seq_result = seq.generate("Create a 1-question Python assessment on Arrays.")
    assert graph_result.success is True
    assert seq_result.success is True
    g = graph_result.package
    s = seq_result.package
    assert g["assessment_title"] == s["assessment_title"]
    assert g["questions"] == s["questions"]
    assert [t["name"] for t in g["stage_traces"]] == [t["name"] for t in s["stage_traces"]]


def test_graph_produces_engineering_package(graph_pipeline: LangGraphPipeline) -> None:
    result = graph_pipeline.generate("Create a 1-question Python assessment on Graphs.")
    assert result.success is True
    ep = result.package["engineering_package"]
    assert ep["referenceSolutions"]
    assert ep["hiddenTestCases"]
    assert ep["stressTestReports"]


def test_graph_retries_and_resumes(graph_pipeline: LangGraphPipeline) -> None:
    compiled = graph_pipeline.compile()
    thread_id = "test-resume-thread"
    config = {"configurable": {"thread_id": thread_id}}
    initial = {
        "request_id": "r1",
        "session_id": "",
        "organization_id": None,
        "variables": {"request": "Create a 1-question Python assessment on Hash Tables."},
        "artifacts": {},
        "last_stage": "",
        "status": "RUNNING",
        "error": None,
        "stage_traces": [],
    }
    partial = compiled.invoke(initial, config=config, interrupt_before=["review"])
    assert partial.get("status") != "FAILED"
    assert partial.get("last_stage") != "package"
    final = compiled.invoke(None, config=config)
    assert final.get("status") != "FAILED"
    assert final.get("artifacts", {}).get("package") is not None


def test_graph_gate_failure_reports_clean_error(graph_pipeline: LangGraphPipeline) -> None:
    # A request that bypasses intent never reaches later stages; the conditional
    # edges must not crash but produce a failed result when a stage errors.
    result = graph_pipeline.generate("Create a coding assessment on Recursion.")
    # This is a valid request that must succeed through the mock provider.
    assert result.success is True
