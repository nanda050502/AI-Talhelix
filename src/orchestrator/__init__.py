"""Pipeline orchestration.

V2: this module is a thin facade over the engineering pipeline. Orchestration
now lives in ``src.engineering.pipeline`` and every artifact is owned by a
dedicated stage module in ``src.engineering.stages``.

``GenerationPipeline`` is kept as an alias for backward compatibility so the
API layer, tests, and evaluation harness continue to import from here.
"""

from __future__ import annotations

from src.engineering import EngineeringPipeline, PipelineResult

# Backward-compatible alias: v1 code imported GenerationPipeline from here.
GenerationPipeline = EngineeringPipeline

__all__ = ["EngineeringPipeline", "GenerationPipeline", "PipelineResult"]
