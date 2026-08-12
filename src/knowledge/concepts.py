"""Internal concept knowledge base.

The offline ground truth for topic-based acquisition. Maps a topic to the
canonical algorithmic concept knowledge (algorithm, complexity, constraints,
edge cases) used to ground original assessments. This is the only source that
can honestly report ``concept`` provenance.
"""

from __future__ import annotations

import re

from src.knowledge.base import EducationalKnowledgeProfile

# topic -> canonical algorithmic concept knowledge.
CONCEPT_INDEX: dict[str, dict[str, list[str] | str]] = {
    "Graphs": {
        "algorithm": "Breadth-First Search",
        "complexity": "O(V + E)",
        "constraints": ["1 <= V <= 10^5", "1 <= E <= 2 * 10^5"],
        "edgeCases": ["disconnected components", "empty graph", "single vertex", "self-loops"],
    },
    "Graph": {
        "algorithm": "Breadth-First Search",
        "complexity": "O(V + E)",
        "constraints": ["1 <= V <= 10^5", "1 <= E <= 2 * 10^5"],
        "edgeCases": ["disconnected components", "empty graph", "single vertex", "self-loops"],
    },
    "Dynamic Programming": {
        "algorithm": "Dynamic Programming (memoization)",
        "complexity": "O(N * K)",
        "constraints": ["1 <= N <= 10^3", "0 <= K <= N"],
        "edgeCases": ["empty array", "duplicate values", "maximum input size", "sorted data"],
    },
    "Dp": {
        "algorithm": "Dynamic Programming (memoization)",
        "complexity": "O(N * K)",
        "constraints": ["1 <= N <= 10^3", "0 <= K <= N"],
        "edgeCases": ["empty array", "duplicate values", "maximum input size", "sorted data"],
    },
    "Sorting": {
        "algorithm": "Comparison sort (merge sort)",
        "complexity": "O(N log N)",
        "constraints": ["1 <= N <= 10^5", "-10^9 <= A[i] <= 10^9"],
        "edgeCases": [
            "already sorted data",
            "reverse sorted data",
            "all duplicate values",
            "single element",
        ],
    },
    "Binary Search": {
        "algorithm": "Binary Search",
        "complexity": "O(log N)",
        "constraints": ["1 <= N <= 10^6", "-10^9 <= A[i] <= 10^9"],
        "edgeCases": [
            "target smaller than all elements",
            "target larger than all",
            "duplicate targets",
            "empty array",
        ],
    },
    "Array": {
        "algorithm": "Two pointers / prefix sums",
        "complexity": "O(N)",
        "constraints": ["1 <= N <= 10^5", "-10^9 <= A[i] <= 10^9"],
        "edgeCases": [
            "empty array",
            "single element",
            "all equal elements",
            "negative values",
            "integer overflow",
        ],
    },
    "Arrays & Strings": {
        "algorithm": "Two pointers / prefix sums",
        "complexity": "O(N)",
        "constraints": ["1 <= N <= 10^5", "-10^9 <= A[i] <= 10^9"],
        "edgeCases": [
            "empty input",
            "single element",
            "all equal characters",
            "unicode characters",
        ],
    },
    "String": {
        "algorithm": "Sliding window",
        "complexity": "O(N)",
        "constraints": ["1 <= |S| <= 10^5"],
        "edgeCases": [
            "empty string",
            "single character",
            "all identical characters",
            "maximum length",
        ],
    },
    "Tree": {
        "algorithm": "Depth-First Search",
        "complexity": "O(N)",
        "constraints": ["1 <= N <= 10^5"],
        "edgeCases": ["single node", "skewed tree (worst case depth)", "unbalanced tree"],
    },
    "Recursion": {
        "algorithm": "Recursion with pruning",
        "complexity": "exponential worst case",
        "constraints": ["1 <= N <= 12"],
        "edgeCases": ["recursion limit", "base case at minimum input", "deep recursion"],
    },
    "Hash": {
        "algorithm": "Hash table lookup",
        "complexity": "O(N) average",
        "constraints": ["1 <= N <= 10^5", "-10^9 <= A[i] <= 10^9"],
        "edgeCases": ["all unique values", "all duplicate values", "empty input"],
    },
    "Hash Tables": {
        "algorithm": "Hash table lookup",
        "complexity": "O(N) average",
        "constraints": ["1 <= N <= 10^5", "-10^9 <= A[i] <= 10^9"],
        "edgeCases": ["all unique values", "all duplicate values", "empty input"],
    },
    "Shortest Path": {
        "algorithm": "Dijkstra's algorithm",
        "complexity": "O((V + E) log V)",
        "constraints": ["1 <= V <= 10^5", "1 <= E <= 2 * 10^5", "0 <= W <= 10^9"],
        "edgeCases": [
            "disconnected graph",
            "self-loops",
            "zero-weight edges",
            "large weights (overflow risk)",
        ],
    },
    "Backtracking": {
        "algorithm": "Backtracking with constraint pruning",
        "complexity": "exponential worst case",
        "constraints": ["1 <= N <= 12"],
        "edgeCases": ["minimum input", "maximum input", "no valid solution", "recursion limits"],
    },
    "Algorithms": {
        "algorithm": "Sorting + greedy scan",
        "complexity": "O(N log N)",
        "constraints": ["1 <= N <= 10^5"],
        "edgeCases": ["empty input", "single element", "already sorted", "reverse sorted"],
    },
}

_OBJECTIVES = [
    "Measures correct algorithmic reasoning",
    "Validates worst-case complexity understanding",
    "Assesses edge-case handling",
]

_EDITORIAL = (
    "A %s approach is expected. The candidate should reason about the input "
    "contract, select the appropriate data structure and algorithm, and "
    "defend the resulting time and space complexity while covering the "
    "stated boundary cases."
)


def slugify(text: str) -> str:
    """Normalize free text into a provenance slug (``concept:<slug>``)."""
    lowered = text.lower()
    return re.sub(r"[^a-z0-9]+", "-", lowered).strip("-")


def concept_for(topic: str) -> dict[str, list[str] | str]:
    """Return the canonical concept knowledge for a topic (safe fallback)."""
    return CONCEPT_INDEX.get(topic, CONCEPT_INDEX["Algorithms"])


def _str(value: list[str] | str) -> str:
    return str(value)


def _list(value: list[str] | str) -> list[str]:
    return value if isinstance(value, list) else [str(value)]


def search_concepts(
    topic: str, difficulty: str, limit: int = 1
) -> list[EducationalKnowledgeProfile]:
    """Return concept-grounded profiles for a topic (internal knowledge base).

    These profiles carry ``concept`` provenance: they describe the underlying
    algorithmic idea, never a copied external problem statement.
    """
    concept = concept_for(topic)
    algorithm = _str(concept["algorithm"])
    profiles: list[EducationalKnowledgeProfile] = []
    for _ in range(limit):
        profiles.append(
            EducationalKnowledgeProfile(
                source=f"concept:{slugify(topic) or 'topic'}",
                platform="concept",
                title=f"{topic} concept",
                slug=slugify(topic) or "topic",
                difficulty=difficulty,
                topics=[topic],
                constraints=_list(concept["constraints"]),
                algorithm=algorithm,
                complexity=_str(concept["complexity"]),
                edgeCases=_list(concept["edgeCases"]),
                editorial=_EDITORIAL % algorithm,
                learningObjectives=list(_OBJECTIVES),
                reference="",
                examples=[],
                verified=False,
            )
        )
    return profiles
