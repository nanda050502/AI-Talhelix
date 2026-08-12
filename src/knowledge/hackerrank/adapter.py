"""HackerRank repository adapter.

Implements the full knowledge adapter contract for the HackerRank platform.
A live integration is expected to call the HackerRank API and return matched
problems with ``hackerrank:<slug>`` provenance. Offline there is no curated
HackerRank data, so both ``search`` and ``resolve`` return nothing rather than
fabricate a platform match; the resolution chain then falls back to the
internal concept knowledge base with honest ``concept`` provenance.
"""

from __future__ import annotations

from src.knowledge.base import EducationalKnowledgeProfile, KnowledgeAdapter

HACKERRANK_BASE_URL = "https://www.hackerrank.com/challenges/{slug}"


class HackerRankAdapter(KnowledgeAdapter):
    """Look up HackerRank problems.

    The contract is exercised fully even offline: ``search`` returns profiles
    for problems the platform genuinely holds (none while no curated data or
    network access is configured) and ``resolve`` identifies a referenced
    problem by its HackerRank id or slug (also none offline).
    """

    platform = "hackerrank"
    platform_label = "HackerRank"
    base_url = HACKERRANK_BASE_URL
    # Offline the platform cannot be consulted; results are never invented.
    offline_available = False
    _offline_reason = (
        "No curated HackerRank profiles and no live API access are configured; "
        "returning no results is the honest outcome."
    )

    def search(
        self, topic: str, difficulty: str, limit: int = 2
    ) -> list[EducationalKnowledgeProfile]:
        """Search HackerRank for a topic; empty offline (never fabricated).

        With a live integration this would query the HackerRank API and return
        one profile per matched problem, each carrying ``hackerrank:<slug>``
        provenance. Offline, returning an empty list keeps provenance honest.
        """
        # Network/curated-data integration point. See _offline_reason.
        return []

    def resolve(self, text: str) -> EducationalKnowledgeProfile | None:
        """Resolve a referenced HackerRank problem; ``None`` offline.

        A live integration would match ``text`` against HackerRank slugs and
        challenge identifiers. Offline nothing can be confirmed as belonging to
        HackerRank, so the honest result is ``None`` — the resolution chain
        degrades to the internal concept knowledge base.
        """
        # Network/curated-data integration point. See _offline_reason.
        return None
