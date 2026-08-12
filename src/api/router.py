"""FastAPI application for the Assessment Authoring AI platform."""

from __future__ import annotations

from typing import Any, Union

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from src.api.envelope import error, success
from src.config import get_settings
from src.engineering import EngineeringPipeline, ProviderRouter
from src.engineering.contracts import EngineeringPackage
from src.engineering.graph_pipeline import LangGraphPipeline
from src.orchestrator import GenerationPipeline, PipelineResult
from src.providers import AIProvider
from src.validators import validate_assessment
from src.validators.executor import evaluate_python_code
from src.validators.v2 import validate_engineering_package


class GenerateRequest(BaseModel):
    """Payload for POST /generate-assessment."""

    request: str = Field(..., min_length=1, description="Natural language assessment request.")
    organization_id: str | None = None
    provider: str | None = None


class GenerateV2Request(BaseModel):
    """Payload for POST /generate-assessment/v2."""

    request: str = Field(..., min_length=1, description="Natural language assessment request.")
    organization_id: str | None = None
    provider: str | None = None
    orchestrator: str = Field(
        "sequential",
        description="Orchestrator: 'sequential' (EngineeringPipeline) or 'graph' (LangGraph).",
    )
    stage_map: dict[str, str | list | None] | None = None


class AssessmentPayload(BaseModel):
    """Payload for POST /validate and POST /review."""

    assessment: dict[str, Any] = Field(...)


class ExecuteRequest(BaseModel):
    """Payload for POST /execute: run user code against test cases."""

    code: str = Field(..., min_length=1, description="User source code to execute.")
    language: str = Field("python", description="Target language; only Python is executable today.")
    test_cases: list[dict[str, Any]] = Field(
        default_factory=list, description="Test cases with input/expected_output."
    )


def create_pipeline(request: Request) -> GenerationPipeline:
    """Build a pipeline from the request app state (provider + registry)."""
    settings = get_settings()
    registry = request.app.state.registry
    provider: AIProvider = request.app.state.provider
    return GenerationPipeline(provider=provider, registry=registry, settings=settings)


def create_engineering_pipeline(
    request: Request, stage_map: dict | None = None, orchestrator: str = "sequential"
) -> EngineeringPipeline | LangGraphPipeline:
    """Build the V2 engineering pipeline from request app state."""
    settings = get_settings()
    registry = request.app.state.registry
    router = ProviderRouter(
        settings=settings,
        default_provider=request.app.state.provider,
        stage_map=stage_map or {},
    )
    pipeline_cls = LangGraphPipeline if orchestrator == "graph" else EngineeringPipeline
    return pipeline_cls(router=router, registry=registry, settings=settings)


def build_router() -> APIRouter:
    """Create the versioned API router mounted at /api/v1/."""
    router = APIRouter()

    @router.get("/health")
    def health(request: Request) -> dict[str, Any]:
        settings = get_settings()
        provider: AIProvider = request.app.state.provider
        provider_health = provider.health() if hasattr(provider, "health") else {}
        return success(
            {
                "status": "ok",
                "app": settings.app_name,
                "provider": {
                    "name": provider.name.value if hasattr(provider, "name") else None,
                    "healthy": provider_health.get("healthy", True),
                    "model": getattr(provider, "_model", None) or settings.default_model,
                },
            },
            metadata={"apiVersion": "v1", "defaultProvider": settings.default_provider},
        )

    @router.get("/pipeline/status")
    def pipeline_status() -> dict[str, Any]:
        return success(
            {"status": "idle", "stage": "awaiting request"},
            metadata={"provider": get_settings().default_provider},
        )

    @router.post("/generate-assessment", response_model=None)
    def generate_assessment(
        payload: GenerateRequest, request: Request
    ) -> Union[dict[str, Any], JSONResponse]:
        request_id = request.headers.get("X-Request-ID", "")
        pipeline = create_pipeline(request)
        result: PipelineResult = pipeline.generate(
            payload.request,
            request_id=request_id,
            organization_id=payload.organization_id,
        )
        if not result.success:
            return error(
                "GENERATION_FAILED",
                result.error or "Assessment generation failed",
                request_id=request_id,
                status_code=422,
            )
        return success(
            {"assessment": result.package, "validation": result.validation},
            metadata={"requestId": request_id},
            request_id=request_id,
        )

    @router.post("/validate")
    def validate(payload: AssessmentPayload) -> dict[str, Any]:
        outcome = validate_assessment(payload.assessment)
        return success(
            outcome.as_dict(),
            metadata={"approved": outcome.approved},
        )

    @router.post("/generate-assessment/v2", response_model=None)
    def generate_assessment_v2(
        payload: GenerateV2Request, request: Request
    ) -> Union[dict[str, Any], JSONResponse]:
        request_id = request.headers.get("X-Request-ID", "")
        stage_map = None
        if payload.stage_map:
            stage_map = {
                name: tuple(spec) if isinstance(spec, list) else spec
                for name, spec in payload.stage_map.items()
            }
        pipeline = create_engineering_pipeline(request, stage_map, payload.orchestrator)
        result: PipelineResult = pipeline.generate(
            payload.request,
            request_id=request_id,
            organization_id=payload.organization_id,
        )
        if not result.success:
            return error(
                "GENERATION_FAILED",
                result.error or "Assessment generation failed",
                request_id=request_id,
                status_code=422,
            )
        package = result.package or {}
        engineering_package = package.get("engineering_package") or {}

        v2_outcome = validate_engineering_package(
            EngineeringPackage.model_validate(engineering_package)
        )
        return success(
            {
                "assessment": package,
                "engineering_package": engineering_package,
                "validation": result.validation,
                "engineering_validation": v2_outcome.as_dict(),
            },
            metadata={
                "requestId": request_id,
                "apiVersion": "v2",
                "orchestrator": payload.orchestrator,
                "engineeringApproved": v2_outcome.approved,
            },
            request_id=request_id,
        )

    @router.post("/validate/v2")
    def validate_v2(payload: AssessmentPayload) -> dict[str, Any]:
        """Validate a full engineering package payload."""
        outcome = validate_engineering_package(
            EngineeringPackage.model_validate(payload.assessment)
        )
        return success(
            outcome.as_dict(),
            metadata={"engineeringApproved": outcome.approved},
        )

    @router.post("/execute", response_model=None)
    def execute(payload: ExecuteRequest, request: Request) -> Union[dict[str, Any], JSONResponse]:
        """Execute user code against test cases in the sandboxed subprocess."""
        request_id = request.headers.get("X-Request-ID", "")
        language = (payload.language or "python").lower()
        if language != "python":
            return error(
                "UNSUPPORTED_LANGUAGE",
                f"Language '{language}' is not executable yet; only Python is supported.",
                request_id=request_id,
                status_code=501,
            )
        try:
            summary = evaluate_python_code(payload.code, payload.test_cases)
        except Exception as exc:
            return error(
                "EXECUTION_FAILED",
                str(exc),
                request_id=request_id,
                status_code=500,
            )
        status = (
            "Accepted"
            if summary.syntax_valid and summary.passed_cases == summary.total_cases
            else "Wrong Answer" if summary.syntax_valid else "Runtime Error"
        )
        return success(
            {
                "status": status,
                "syntax_valid": summary.syntax_valid,
                "passed_count": summary.passed_cases,
                "total_count": summary.total_cases,
                "execution_score": summary.execution_score,
                "compilation_error": summary.compilation_error,
                "cases": [
                    {
                        "input": c.input,
                        "expected": c.expected_output,
                        "actual": c.actual_output,
                        "passed": c.passed,
                        "error": c.error,
                        "runtime_ms": c.runtime_ms,
                    }
                    for c in summary.cases_detail
                ],
            },
            metadata={"requestId": request_id, "language": "python"},
            request_id=request_id,
        )

    @router.post("/review")
    def review(payload: AssessmentPayload) -> dict[str, Any]:
        """Review an assessment's questions via the completeness review agents."""
        from src.engineering.stages.review import review_question

        assessment = payload.assessment
        questions = assessment.get("questions", []) or []
        reviews = [review_question(q) for q in questions if isinstance(q, dict)]
        approved = all(r["status"] == "APPROVED" for r in reviews) if reviews else False
        return success(
            {
                "status": "APPROVED" if approved else "NEEDS_REVISION",
                "reviews": reviews,
            },
            metadata={"reviewer": "ai", "approved": approved},
        )

    return router
