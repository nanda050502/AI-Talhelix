"""GeeksforGeeks repository adapter.

Implements the full knowledge adapter contract for the GeeksforGeeks platform.
A live integration is expected to scrape or query GeeksforGeeks practice
problems and return matched problems with ``gfg:<slug>`` provenance. Offline
there is no curated GeeksforGeeks data, so both ``search`` and ``resolve``
return nothing rather than fabricate a platform match; the resolution chain
then falls back to the internal concept knowledge base with honest ``concept``
provenance.
"""

from __future__ import annotations

from src.knowledge.base import EducationalKnowledgeProfile, KnowledgeAdapter

GFG_BASE_URL = "https://www.geeksforgeeks.org/problems/{slug}"


class GFGAdapter(KnowledgeAdapter):
    """Look up GeeksforGeeks problems.

    The contract is exercised fully even offline: ``search`` returns profiles
    for problems the platform genuinely holds (none while no curated data or
    network access is configured) and ``resolve`` identifies a referenced
    problem by its GeeksforGeeks slug (also none offline).
    """

    platform = "gfg"
    platform_label = "GeeksforGeeks"
    base_url = GFG_BASE_URL
    # Offline the platform cannot be consulted; results are never invented.
    offline_available = False
    _offline_reason = (
        "No curated GeeksforGeeks profiles and no live data source are "
        "configured; returning no results is the honest outcome."
    )

    def search(
        self, topic: str, difficulty: str, limit: int = 2
    ) -> list[EducationalKnowledgeProfile]:
        """Search GeeksforGeeks for a topic; empty offline (never fabricated).

        With a live integration this would query GeeksforGeeks practice data
        and return one profile per matched problem, each carrying ``gfg:<slug>``
        provenance. Offline, returning an empty list keeps provenance honest.
        """
        # Network/curated-data integration point. See _offline_reason.
        return []

    def resolve(self, text: str) -> EducationalKnowledgeProfile | None:
        """Resolve a referenced GeeksforGeeks problem; ``None`` offline.

        A live integration would match ``text`` against GeeksforGeeks slugs.
        Offline nothing can be confirmed as belonging to GeeksforGeeks, so the
        honest result is ``None`` — the resolution chain degrades to the
        internal concept knowledge base.
        """
        # Network/curated-data integration point. See _offline_reason.
        return None
