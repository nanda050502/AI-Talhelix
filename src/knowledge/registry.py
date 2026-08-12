"""Knowledge adapter registry and resolution chain.

Resolution order (honest, offline-first): the internal concept knowledge base
grounds every topic; registered platform adapters add results only when their
platform genuinely holds the problem. Provenance is per-result: an adapter
never claims a platform it did not actually source content from.
"""

from __future__ import annotations

from src.knowledge.base import EducationalKnowledgeProfile, KnowledgeAdapter
from src.knowledge.concepts import search_concepts
from src.knowledge.gfg.adapter import GFGAdapter
from src.knowledge.hackerrank.adapter import HackerRankAdapter
from src.knowledge.leetcode.adapter import LeetCodeAdapter

_DEFAULT_ADAPTER_TYPES: tuple[type[KnowledgeAdapter], ...] = (
    LeetCodeAdapter,
    HackerRankAdapter,
    GFGAdapter,
)

_adapters: list[KnowledgeAdapter] = [adapter_type() for adapter_type in _DEFAULT_ADAPTER_TYPES]


def register_adapter(adapter: KnowledgeAdapter) -> None:
    """Register (replace by platform) an additional repository adapter."""
    global _adapters
    _adapters = [a for a in _adapters if a.platform != adapter.platform] + [adapter]


def get_adapters() -> list[KnowledgeAdapter]:
    """Return the registered adapters (in resolution order)."""
    return list(_adapters)


def search_knowledge(
    topic: str, difficulty: str, limit: int = 2
) -> list[EducationalKnowledgeProfile]:
    """Search the concept base plus every registered adapter.

    The concept result stays first so topic-based acquisition remains grounded
    in the internal knowledge base; platform results follow with their own
    honest provenance and duplicate sources are dropped.
    """
    results = search_concepts(topic, difficulty, limit=1)
    seen = {profile.source for profile in results}
    for adapter in get_adapters():
        for profile in adapter.search(topic, difficulty, limit):
            if profile.source and profile.source not in seen:
                results.append(profile)
                seen.add(profile.source)
    return results[:limit]


def resolve_referenced_problem(text: str) -> EducationalKnowledgeProfile | None:
    """Resolve a referenced problem (``LeetCode 236``, ``N-Queens``, ...).

    Consults the registered platform adapters in order and returns the first
    profile that genuinely matches; returns ``None`` when nothing is known —
    the caller falls back to the concept knowledge base (honest degradation).
    """
    for adapter in get_adapters():
        profile = adapter.resolve(text)
        if profile is not None:
            return profile
    return None
