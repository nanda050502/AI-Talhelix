"""LangGraph orchestration of the engineering pipeline.

Replaces the fixed ``_STAGES`` sequential loop of :class:`EngineeringPipeline`
with an explicit ``StateGraph``: each engineering stage is a graph node, gate
preconditions become conditional edges (a ``FAILED`` status short-circuits the
remaining chain), and the run is checkpointed through an in-memory saver so it
can be interrupted and resumed.

The graph produces the same ``PipelineResult`` as the sequential pipeline, so
the two orchestrators are drop-in interchangeable.
"""

from __future__ import annotations

import pickle
import time
import uuid
from typing import Any, Callable, Mapping, TypedDict

from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from src.config import Settings, get_settings
from src.engineering.contracts import StageTrace
from src.engineering.gates import GateViolation, validate_gate
from src.engineering.pipeline import PipelineResult
from src.engineering.router import ProviderMapping, ProviderRouter
from src.engineering.stages import (
    AcquisitionStage,
    AlgorithmStage,
    AssemblyStage,
    BoilerplateStage,
    EngineeringStage,
    HiddenTestStage,
    IntentStage,
    MetadataStage,
    PackageStage,
    PlannerStage,
    QuestionStage,
    ReferenceSolutionStage,
    ResearchStage,
    ReviewStage,
    StageContext,
    StressTestStage,
    TestCaseStage,
    ValidationStage,
)
from src.generators.base import GenerationError
from src.prompts import PromptRegistry
from src.providers import AIProvider

_STAGE_CLASSES: dict[str, type[EngineeringStage]] = {
    "intent": IntentStage,
    "planning": PlannerStage,
    "research": ResearchStage,
    "acquisition": AcquisitionStage,
    "algorithm": AlgorithmStage,
    "metadata": MetadataStage,
    "questions": QuestionStage,
    "reference": ReferenceSolutionStage,
    "boilerplate": BoilerplateStage,
    "test_cases": TestCaseStage,
    "hidden_tests": HiddenTestStage,
    "stress_tests": StressTestStage,
    "review": ReviewStage,
    "assembly": AssemblyStage,
    "validation": ValidationStage,
    "package": PackageStage,
}

_DEFAULT_STAGE_ORDER = tuple(_STAGE_CLASSES)


class GraphState(TypedDict, total=False):
    """Serializable state threaded through the graph.

    ``artifacts`` is the shared ``StageContext.artifacts`` dict; nodes write
    their produced artifact into it and LangGraph checkpoints the whole dict.
    """

    request_id: str
    session_id: str
    organization_id: str | None
    variables: dict[str, Any]
    artifacts: dict[str, Any]
    last_stage: str
    status: str
    error: str | None
    stage_traces: list[dict[str, Any]]


class PickleSerde:
    """SerializerProtocol implementation using pickle.

    ``StageContext.artifacts`` may hold arbitrary objects (pydantic models,
    numpy-free lists, code strings), so checkpointing uses pickle rather than
    the JSON default. In-memory only; not for cross-process persistence.
    """

    def dumps_typed(self, obj: Any) -> tuple[str, bytes]:
        return "pickle", pickle.dumps(obj, protocol=pickle.HIGHEST_PROTOCOL)

    def loads_typed(self, data: tuple[str, bytes]) -> Any:
        return pickle.loads(data[1])


def _context_from_state(state: Mapping[str, Any], request_id: str) -> StageContext:
    """Build a StageContext that shares the graph state's ``artifacts`` dict."""
    ctx = StageContext(
        request_id=request_id,
        session_id=state.get("session_id", ""),
        organization_id=state.get("organization_id"),
        variables=state.get("variables") or {},
    )
    artifacts = state.get("artifacts")
    if isinstance(artifacts, dict):
        ctx.artifacts = artifacts
    return ctx


class LangGraphPipeline:
    """StateGraph orchestration of the 16 engineering stages."""

    def __init__(
        self,
        provider: AIProvider | None = None,
        registry: PromptRegistry | None = None,
        settings: Settings | None = None,
        router: ProviderRouter | None = None,
        stage_map: ProviderMapping | None = None,
    ) -> None:
        self._settings = settings or get_settings()
        self._router = router or ProviderRouter(
            settings=self._settings,
            default_provider=provider,
            stage_map=stage_map,
        )
        self._provider = self._router.default_provider
        self._registry = registry or self._build_registry()
        self._stages = self._build_stages()
        self._max_retries = max(1, self._settings.max_retries)
        self._saver = InMemorySaver(serde=PickleSerde())
        self._graph = self._build_graph()
        self._compiled = self._graph.compile(checkpointer=self._saver)

    def _build_registry(self) -> PromptRegistry:
        reg = PromptRegistry(self._settings.prompts_dir)
        reg.discover()
        return reg

    def _stage_order(self) -> list[str]:
        return list(_STAGE_CLASSES)

    def _build_stages(self) -> list[EngineeringStage]:
        return [
            cls(self._router.resolve(name), self._registry, self._settings)
            for name, cls in _STAGE_CLASSES.items()
        ]

    def _node_for(self, stage: EngineeringStage) -> Callable[[GraphState], dict[str, Any]]:
        router = self._router
        name = stage.name
        max_retries = self._max_retries

        def node(state: GraphState) -> dict[str, Any]:
            ctx = _context_from_state(state, state.get("request_id", ""))
            try:
                validate_gate(name, ctx)
            except GateViolation as exc:
                return {"status": "FAILED", "error": str(exc), "last_stage": name}
            started = time.perf_counter()
            attempts = 0
            while True:
                try:
                    stage.run(ctx)
                    break
                except GenerationError as exc:
                    attempts += 1
                    if attempts >= max_retries:
                        return {"status": "FAILED", "error": str(exc), "last_stage": name}
                except Exception as exc:  # noqa: BLE001
                    return {
                        "status": "FAILED",
                        "error": f"Pipeline execution error: {exc}",
                        "last_stage": name,
                    }
            duration_ms = int((time.perf_counter() - started) * 1000)
            resolved = router.resolve(name)
            router.record(
                StageTrace(
                    name=name,
                    provider=getattr(resolved.name, "value", str(resolved.name)),
                    model=getattr(resolved, "model", "") or "",
                    status="COMPLETED",
                    durationMs=duration_ms,
                    artifacts=[name] if ctx.artifacts.get(name) else [],
                )
            )
            ctx.artifacts["stage_traces"] = [t.model_dump() for t in router.routing]
            return {
                "artifacts": ctx.artifacts,
                "stage_traces": ctx.artifacts["stage_traces"],
                "last_stage": name,
                "status": "RUNNING",
                "error": None,
            }

        return node

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(GraphState)
        for stage in self._stages:
            graph.add_node(stage.name, self._node_for(stage))  # type: ignore[arg-type]
        order = self._stage_order()
        graph.add_edge(START, order[0])
        for index, name in enumerate(order[:-1]):
            graph.add_conditional_edges(name, _next_or_end(order[index + 1]))  # type: ignore[arg-type]
        graph.add_conditional_edges(order[-1], _next_or_end(END))  # type: ignore[arg-type]
        return graph

    def compile(self) -> Any:
        """Return the compiled graph (with an in-memory checkpoint saver)."""
        return self._compiled

    def generate(
        self,
        request: str,
        request_id: str = "",
        thread_id: str | None = None,
        session_id: str = "",
        organization_id: str | None = None,
    ) -> PipelineResult:
        """Run the graph and return a ``PipelineResult`` mirroring the v1 API."""
        thread_id = thread_id or uuid.uuid4().hex
        config: RunnableConfig = {"configurable": {"thread_id": thread_id}}
        initial = GraphState(
            request_id=request_id,
            session_id=session_id,
            organization_id=organization_id,
            variables={"request": request},
            artifacts={},
            last_stage="",
            status="RUNNING",
            error=None,
            stage_traces=[],
        )
        result = self._compiled.invoke(dict(initial), config=config)
        return self._result_from_state(result)

    def resume(self, thread_id: str) -> PipelineResult:
        """Resume a previously-interrupted run from its checkpoint."""
        config: RunnableConfig = {"configurable": {"thread_id": thread_id}}
        result = self._compiled.invoke(None, config=config)
        return self._result_from_state(result)

    def _result_from_state(self, state: dict[str, Any]) -> PipelineResult:
        status = state.get("status", "RUNNING")
        if status == "FAILED":
            return PipelineResult(False, None, None, error=state.get("error"), status="FAILED")
        artifacts = state.get("artifacts") or {}
        package = artifacts.get("package")
        traces = state.get("stage_traces") or []
        engineering_package = artifacts.get("engineering_package")
        if isinstance(package, dict):
            package["stage_traces"] = traces
            if engineering_package is not None and hasattr(engineering_package, "model_dump"):
                package["engineering_package"] = engineering_package.model_dump(mode="json")
        return PipelineResult(
            success=True,
            package=package,
            validation=artifacts.get("validation"),
            status="COMPLETED",
        )


def _next_or_end(destination: str) -> Callable[[dict[str, Any]], str]:
    """Conditional edge: go to ``destination`` unless the run already failed."""

    def route(state: dict[str, Any]) -> str:
        return END if state.get("status") == "FAILED" else destination

    return route
