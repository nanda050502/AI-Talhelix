"""Question Acquisition Engine.

The entry point for every question. Determines the optimal acquisition
strategy (search / original / hybrid) rather than blindly generating. Search
adapters are currently deterministic stubs so the pipeline stays runnable with
the Mock provider; real repository integrations are pluggable later.
"""

from __future__ import annotations

import re

from src.engineering.contracts import AcquisitionInsights, AcquisitionRecord
from src.engineering.stages.acquire.modes import (
    acquire_hybrid,
    acquire_original,
    acquire_search,
)
from src.engineering.stages.acquire.repositories import search_repositories

ACQUISITION_MODES = ("search", "original", "hybrid")
DEFAULT_MODE = "hybrid"

_ORIGINAL_HINTS = re.compile(
    r"\boriginal\b|\bfrom scratch\b|\bnew problem\b|\bnot based on\b|\bno reference\b",
    re.IGNORECASE,
)
_SEARCH_INTENT = re.compile(
    r"\bsearch(?:es|ing)?\s+for\b|\bfind existing\b|\bfrom a repo\b|\breuse\b",
    re.IGNORECASE,
)
_SEARCH_HINTS = re.compile(
    r"\bsearch(?:es|ing)?\b|\bfind existing\b|\bfrom a repo\b|\breuse\b",
    re.IGNORECASE,
)
# "binary search" / "searching" are algorithm terms, not acquisition intent.
_BINARY_SEARCH = re.compile(r"\bbinary search\b|\bsearching\b|\bsearch algorithm", re.IGNORECASE)


class AcquisitionEngine:
    """Determines the acquisition strategy and runs it for a question topic."""

    def decide_mode(self, request: str, requested_mode: str | None = None) -> str:
        """Choose the acquisition mode.

        Explicit user preference wins; otherwise hybrid is the recommended
        default. Explicit signals override: "original"/"from scratch" select
        original authoring; a standalone "search/reuse/find existing" signal
        selects repository-grounded acquisition. Algorithm terms such as
        "binary search" never trigger search mode.
        """
        if requested_mode and requested_mode in ACQUISITION_MODES:
            return requested_mode
        lower = request.lower()
        if _ORIGINAL_HINTS.search(lower):
            return "original"
        # Explicit search intent ("Search for a problem...") wins over the
        # binary-search algorithm guard below.
        if _SEARCH_INTENT.search(lower) and re.search(
            r"question|problem|assessment|repo|repository|leetcode|platform", lower
        ):
            return "search"
        if _BINARY_SEARCH.search(lower):
            return DEFAULT_MODE
        if _SEARCH_HINTS.search(lower) and re.search(
            r"question|problem|assessment|repo|repository|leetcode|platform", lower
        ):
            return "search"
        return DEFAULT_MODE

    def acquire(
        self,
        topic: str,
        difficulty: str,
        mode: str | None = None,
        request: str = "",
    ) -> AcquisitionRecord:
        """Acquire question material for a topic using the resolved mode."""
        mode = mode or DEFAULT_MODE
        if mode == "search":
            return acquire_search(topic, difficulty, request)
        if mode == "original":
            return acquire_original(topic, difficulty, request)
        return acquire_hybrid(topic, difficulty, request)


__all__ = [
    "ACQUISITION_MODES",
    "AcquisitionEngine",
    "AcquisitionInsights",
    "AcquisitionRecord",
    "DEFAULT_MODE",
    "search_repositories",
]
