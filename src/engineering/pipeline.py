"""Engineering pipeline.

Runs the ordered engineering stages over a request and produces a
``PipelineResult``. This is the successor to the v1 monolithic
``GenerationPipeline``: orchestration lives here, and every artifact is owned
by a dedicated stage module.
"""

from __future__ import annotations

import time
from datetime import datetime, timezone
from typing import Any

from src.config import Settings, get_settings
from src.engineering.contracts import StageTrace
from src.engineering.gates import validate_gate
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


class PipelineResult:
    """Final outcome of a pipeline run."""

    def __init__(
        self,
        success: bool,
        package: dict[str, Any] | None,
        validation: dict[str, Any] | None,
        error: str | None = None,
        status: str = "COMPLETED",
    ) -> None:
        self.success = success
        self.package = package
        self.validation = validation
        self.error = error
        self.status = status
        self.completed_at = datetime.now(timezone.utc)

    def as_dict(self) -> dict[str, Any]:
        return {
            "success": self.success,
            "status": self.status,
            "error": self.error,
            "package": self.package,
            "validation": self.validation,
            "completed_at": self.completed_at.isoformat(),
        }


class EngineeringPipeline:
    """Executes the full assessment engineering workflow."""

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

    def _build_registry(self) -> PromptRegistry:
        reg = PromptRegistry(self._settings.prompts_dir)
        reg.discover()
        return reg

    def _stage_names(self) -> list[str]:
        return [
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

    def _build_stages(self) -> list[EngineeringStage]:
        stages = [
            IntentStage,
            PlannerStage,
            ResearchStage,
            AcquisitionStage,
            AlgorithmStage,
            MetadataStage,
            QuestionStage,
            ReferenceSolutionStage,
            BoilerplateStage,
            TestCaseStage,
            HiddenTestStage,
            StressTestStage,
            ReviewStage,
            AssemblyStage,
            ValidationStage,
            PackageStage,
        ]
        return [
            cls(self._router.resolve(name), self._registry, self._settings)
            for cls, name in zip(stages, self._stage_names())
        ]

    def generate(
        self,
        request: str,
        request_id: str = "",
        session_id: str = "",
        organization_id: str | None = None,
    ) -> PipelineResult:
        """Run the ordered engineering lifecycle."""
        context = StageContext(
            request_id=request_id,
            session_id=session_id,
            organization_id=organization_id,
            variables={"request": request},
        )

        try:
            for stage in self._stages:
                validate_gate(stage.name, context)
                started = time.perf_counter()
                stage.run(context)
                duration_ms = int((time.perf_counter() - started) * 1000)
                self._router.record(
                    StageTrace(
                        name=stage.name,
                        provider=self._router.resolve(stage.name).name.value,
                        model=getattr(self._router.resolve(stage.name), "model", "")
                        or "",
                        status="COMPLETED",
                        durationMs=duration_ms,
                        artifacts=context.artifacts.get(stage.name, None)
                        and [stage.name]
                        or [],
                    )
                )
                context.artifacts["stage_traces"] = [
                    t.model_dump() for t in self._router.routing
                ]
            package = context.artifacts.get("package")
            engineering_package = context.artifacts.get("engineering_package")
            if isinstance(package, dict):
                package["stage_traces"] = [t.model_dump() for t in self._router.routing]
                if engineering_package is not None:
                    package["engineering_package"] = engineering_package.model_dump(
                        mode="json"
                    )
            return PipelineResult(
                success=True,
                package=package,
                validation=context.artifacts.get("validation"),
            )
        except GenerationError as exc:
            return PipelineResult(False, None, None, error=str(exc), status="FAILED")
        except Exception as exc:
            return PipelineResult(
                False,
                None,
                None,
                error=f"Pipeline execution error: {exc}",
                status="FAILED",
            )
