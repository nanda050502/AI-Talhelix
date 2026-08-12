"""Engineering stage base classes.

An engineering stage owns exactly one artifact and follows the lifecycle
contract: validate inputs, produce its artifact, then allow the next stage
to proceed. Stages never mutate another stage's artifacts.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from src.config import Settings, get_settings
from src.generators.base import AgentContext
from src.providers import AIProvider


class StageContext(AgentContext):
    """Execution context threaded through the engineering stages.

    Extends ``AgentContext`` with a lightweight variable-extension helper so
    stages can compose inputs without mutating shared state.
    """

    def with_variables(self, **extra: Any) -> "StageContext":
        merged = StageContext(
            request_id=self.request_id,
            session_id=self.session_id,
            organization_id=self.organization_id,
            variables={**self.variables, **extra},
        )
        merged.artifacts = self.artifacts
        return merged


class EngineeringStage(ABC):
    """One lifecycle step that produces exactly one artifact."""

    name: str = ""

    def __init__(
        self,
        provider: AIProvider,
        registry: Any,
        settings: Settings | None = None,
    ) -> None:
        self._provider = provider
        self._registry = registry
        self._settings = settings or get_settings()

    @abstractmethod
    def run(self, context: StageContext) -> None:
        """Execute the stage, writing its artifact into ``context.artifacts``."""
