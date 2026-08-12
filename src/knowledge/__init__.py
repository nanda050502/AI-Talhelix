"""Knowledge layer: trusted repository adapters and the internal concept base.

The purpose of searching is understanding, not copying. Every adapter resolves
problems into an ``EducationalKnowledgeProfile`` with honest provenance — it
records the platform it actually consulted and never fabricates a platform
claim for content it does not have.
"""

from src.knowledge.base import EducationalKnowledgeProfile, KnowledgeAdapter
from src.knowledge.concepts import CONCEPT_INDEX, concept_for, search_concepts
from src.knowledge.registry import (
    get_adapters,
    register_adapter,
    resolve_referenced_problem,
    search_knowledge,
)

__all__ = [
    "CONCEPT_INDEX",
    "EducationalKnowledgeProfile",
    "KnowledgeAdapter",
    "concept_for",
    "get_adapters",
    "register_adapter",
    "resolve_referenced_problem",
    "search_concepts",
    "search_knowledge",
]
