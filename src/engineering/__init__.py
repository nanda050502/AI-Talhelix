"""AI Talhelix V2: Assessment Engineering Platform.

The engineering layer replaces the monolithic generation pipeline with a
lifecycle of specialized stages, each owning exactly one artifact. This
package is additive to the v1 pipeline; the public entry point is the
``EngineeringPipeline`` exposed through ``src.orchestrator``.
"""

from src.engineering.contracts import (
    AcquisitionInsights,
    AcquisitionRecord,
    ComplexitySpec,
    EngineeringPackage,
    EngineeringTraceability,
    HiddenTestSpec,
    QualityScore,
    ReferenceSolutionSpec,
    StageTrace,
    StressTestReport,
    ValidationReport,
)
from src.engineering.pipeline import EngineeringPipeline, PipelineResult
from src.engineering.router import ProviderMapping, ProviderRouter

__all__ = [
    "AcquisitionInsights",
    "AcquisitionRecord",
    "ComplexitySpec",
    "EngineeringPackage",
    "EngineeringPipeline",
    "EngineeringTraceability",
    "HiddenTestSpec",
    "PipelineResult",
    "ProviderMapping",
    "ProviderRouter",
    "QualityScore",
    "ReferenceSolutionSpec",
    "StageTrace",
    "StressTestReport",
    "ValidationReport",
]
