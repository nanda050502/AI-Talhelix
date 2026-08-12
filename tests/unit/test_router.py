"""Tests for the provider router (Phase 5)."""

from src.engineering.contracts import StageTrace
from src.engineering.router import ProviderRouter
from src.providers import MockProvider
from src.providers.base import LLMRequest


class _RecordingProvider(MockProvider):
    def __init__(self, name="recording"):
        super().__init__(name)
        self.calls = 0

    def generate(self, request: LLMRequest):
        self.calls += 1
        return super().generate(request)


def test_default_provider_is_used_for_unmapped_stages():
    default = MockProvider()
    router = ProviderRouter(default_provider=default)
    assert router.resolve("intent") is default
    assert router.resolve("unknown_stage") is default


def test_stage_map_routes_by_name():
    default = MockProvider()
    intent_provider = _RecordingProvider("intent-special")
    router = ProviderRouter(
        default_provider=default,
        stage_map={"intent": intent_provider},
    )
    assert router.resolve("intent") is intent_provider
    assert router.resolve("planning") is default


def test_resolve_is_cached():
    default = MockProvider()
    router = ProviderRouter(default_provider=default)
    assert router.resolve("intent") is router.resolve("intent")


def test_stage_map_string_provider_creates_instance():
    router = ProviderRouter(
        default_provider=MockProvider(),
        stage_map={"intent": "mock"},
    )
    assert router.resolve("intent").name.value == "mock"


def test_unknown_real_provider_degrades_to_mock():
    router = ProviderRouter(
        default_provider=MockProvider(),
        stage_map={"intent": "this_provider_does_not_exist"},
    )
    assert router.resolve("intent").name.value == "mock"


def test_record_appends_trace():
    router = ProviderRouter(default_provider=MockProvider())
    router.record(StageTrace(name="intent", status="COMPLETED", durationMs=5))
    router.record(StageTrace(name="planning", status="COMPLETED", durationMs=3))
    assert len(router.routing) == 2
    assert router.routing[0].name == "intent"
    assert router.routing[1].durationMs == 3


def test_describe_maps_stage_to_provider():
    router = ProviderRouter(
        default_provider=MockProvider(),
        stage_map={"intent": "mock", "questions": ("mock", "qmodel")},
    )
    described = router.describe()
    assert described["intent"] == "mock"
    assert described["questions"] == "mock (qmodel)"


def test_pipeline_stage_map_wires_traceability():
    from src.engineering import EngineeringPipeline

    router = ProviderRouter(
        default_provider=MockProvider(),
        stage_map={"intent": "mock"},
    )
    pipeline = EngineeringPipeline(router=router)
    result = pipeline.generate("Create a 2-question Python assessment on Sorting.")
    assert result.success is True
    traces = (result.package or {}).get("stage_traces", [])
    assert len(traces) == 16
    names = [t["name"] for t in traces]
    assert names == [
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
    assert all(t["status"] == "COMPLETED" for t in traces)
    assert all(t["provider"] == "mock" for t in traces)
