"""FastAPI application factory."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from src.api.envelope import error, success
from src.api.router import build_router
from src.config import get_settings
from src.prompts import PromptRegistry
from src.providers import AIProvider, MockProvider, create_provider

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version="1.0.0", debug=settings.debug)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.state.settings = settings
    app.state.registry = _build_registry(settings.prompts_dir)
    app.state.provider = _build_provider(settings, app.state.registry)

    router = build_router()
    app.include_router(router, prefix=settings.api_base_url.rstrip("/"))

    @app.exception_handler(Exception)
    async def unhandled(_request: Request, exc: Exception) -> Any:
        logger.exception("Unhandled error: %s", exc)
        return error(
            "INTERNAL_ERROR",
            "An internal error occurred",
            status_code=500,
        )

    @app.get("/")
    def root() -> dict[str, Any]:
        return success(
            {"app": settings.app_name, "docs": "/docs", "api": settings.api_base_url},
            metadata={"apiVersion": "v1"},
        )

    return app


def _build_registry(prompts_dir: str) -> PromptRegistry:
    registry = PromptRegistry(prompts_dir)
    registry.discover()
    return registry


def _build_provider(settings, registry: PromptRegistry) -> AIProvider:
    try:
        return create_provider(settings=settings)
    except Exception:
        return MockProvider()


app = create_app()
