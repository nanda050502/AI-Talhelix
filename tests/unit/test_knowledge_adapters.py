"""Tests for the knowledge layer: platform adapters, registry, provenance."""

from __future__ import annotations

from src.engineering.stages.acquire.repositories import search_repositories
from src.knowledge import (
    get_adapters,
    resolve_referenced_problem,
    search_knowledge,
)
from src.knowledge.gfg.adapter import GFGAdapter
from src.knowledge.hackerrank.adapter import HackerRankAdapter
from src.knowledge.leetcode.adapter import LeetCodeAdapter

LC236_REQUEST = (
    "Generate a coding assessment for LeetCode problem 236: "
    "Lowest Common Ancestor of a Binary Tree."
)


def test_leetcode_adapter_resolves_curated_problem() -> None:
    adapter = LeetCodeAdapter()
    profile = adapter.resolve(LC236_REQUEST)
    assert profile is not None
    assert profile.platform == "leetcode"
    assert profile.source == "leetcode:236"
    assert profile.reference
    assert profile.examples
    # A source must never be marked verified by construction.
    assert profile.verified is False


def test_leetcode_adapter_never_fabricates_unknown_problems() -> None:
    adapter = LeetCodeAdapter()
    assert adapter.resolve("Create a 3-question assessment on Sorting.") is None
    assert adapter.resolve("Summarize the pipeline design.") is None


def test_hackerrank_and_gfg_adapters_are_honest_empty() -> None:
    for adapter in (HackerRankAdapter(), GFGAdapter()):
        assert adapter.search("Tree", "MEDIUM") == []
        assert adapter.resolve("Lowest Common Ancestor of a Binary Tree") is None


def test_default_adapters_are_registered() -> None:
    platforms = {adapter.platform for adapter in get_adapters()}
    assert {"leetcode", "hackerrank", "gfg"} <= platforms


def test_search_knowledge_keeps_concept_first_and_honest() -> None:
    profiles = search_knowledge("Graphs", "HARD", limit=4)
    assert profiles
    assert profiles[0].platform == "concept"
    assert profiles[0].source.startswith("concept:")
    assert all("leetcode:" not in p.source for p in profiles)


def test_search_knowledge_adds_curated_platform_result() -> None:
    profiles = search_knowledge("Tree", "MEDIUM", limit=4)
    sources = {p.source for p in profiles}
    assert "concept:tree" in sources
    assert "leetcode:236" in sources


def test_resolve_referenced_problem_via_registry() -> None:
    profile = resolve_referenced_problem(LC236_REQUEST)
    assert profile is not None
    assert profile.source == "leetcode:236"
    assert resolve_referenced_problem("Create a question on Sorting.") is None


def test_search_repositories_provenance_contract() -> None:
    # Topic searches stay grounded in the concept base with honest refs.
    matches = search_repositories("Binary Search", "MEDIUM")
    assert matches[0].repository == "concept"
    assert matches[0].source_ref.startswith("concept:")

    # A curated topic may add a genuine platform result.
    matches = search_repositories("Graphs", "HARD")
    assert all("leetcode:" not in m.source_ref for m in matches)

    matches = search_repositories("Tree", "MEDIUM")
    assert any(m.source_ref == "leetcode:236" for m in matches)
