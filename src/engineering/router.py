"""Provider routing for the engineering pipeline.

The router decouples stage authorship from provider selection: each stage is
assigned a provider (and optional model) by configuration, and every routing
decision is recorded for traceability. Stages that have no explicit mapping
receive the default provider.
"""

from __future__ import annotations

from typing import Any

from src.config import Settings, get_settings
from src.core.constants import ProviderName
from src.engineering.contracts import StageTrace
from src.providers import AIProvider, LLMError, create_provider

ProviderSpec = str | tuple[str, str] | AIProvider | None
ProviderMapping = dict[str, ProviderSpec]
"""Map of stage name -> provider name, (provider, model), or a provider instance."""


class ProviderRouter:
    """Resolve the provider for each engineering stage.

    The router holds a base (default) provider and an optional per-stage
    mapping. Lookups that are absent from the mapping fall back to the default
    provider, and real providers that cannot be constructed (missing API keys)
    degrade to the deterministic ``MockProvider`` so the pipeline still runs.
    """

    def __init__(
        self,
        settings: Settings | None = None,
        default_provider: AIProvider | None = None,
        stage_map: ProviderMapping | None = None,
    ) -> None:
        self._settings = settings or get_settings()
        self._stage_map = dict(stage_map or {})
        self._default = default_provider or create_provider(settings=self._settings)
        self._cache: dict[str, AIProvider] = {}
        self._route_log: list[StageTrace] = []

    @property
    def default_provider(self) -> AIProvider:
        return self._default

    def _spec_for(self, stage_name: str) -> ProviderSpec:
        return self._stage_map.get(stage_name)

    def resolve(self, stage_name: str) -> AIProvider:
        """Return the provider assigned to ``stage_name`` (cached)."""
        if stage_name in self._cache:
            return self._cache[stage_name]

        spec = self._spec_for(stage_name)
        if spec is None:
            provider = self._default
        elif isinstance(spec, AIProvider):
            provider = spec
        elif isinstance(spec, str):
            try:
                provider = create_provider(spec, settings=self._settings)
            except LLMError:
                provider = create_provider(ProviderName.MOCK, settings=self._settings)
        else:
            provider_name = spec[0] if len(spec) > 0 else None
            model = spec[1] if len(spec) > 1 else None
            try:
                provider = create_provider(provider_name, settings=self._settings, model=model)
            except LLMError:
                provider = create_provider(ProviderName.MOCK, settings=self._settings)

        self._cache[stage_name] = provider
        return provider

    def record(self, trace: StageTrace) -> None:
        """Record a completed stage routing decision for traceability."""
        self._route_log.append(trace)

    @property
    def routing(self) -> list[StageTrace]:
        """All stage traces recorded so far, in execution order."""
        return list(self._route_log)

    def describe(self) -> dict[str, Any]:
        """Human-readable summary of the configured stage->provider mapping."""
        described: dict[str, str] = {}
        for name, spec in self._stage_map.items():
            if isinstance(spec, AIProvider):
                name_attr = getattr(spec, "name", "")
                described[name] = str(getattr(name_attr, "value", "") or name_attr)
            elif isinstance(spec, str):
                described[name] = spec
            elif isinstance(spec, tuple):
                provider_label = spec[0] if spec else ""
                model_label = spec[1] if len(spec) > 1 else ""
                described[name] = f"{provider_label}" + (f" ({model_label})" if model_label else "")
            else:
                described[name] = "default"
        return described
