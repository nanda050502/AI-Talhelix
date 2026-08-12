"""Originality Checker (Layer 4).

Detects near-duplicate or highly similar authored content — the signal that an
assessment might have been copied from a source problem statement instead of
rewritten. Uses deterministic token-based similarity (Jaccard + containment)
with no provider call, so plagiarism screening works offline.

The checker is deliberately conservative: it flags *similarity* as a risk to
review, never as an accusation, because real algorithmic problems share
legitimate vocabulary.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

# Words that carry no originality signal.
_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in",
    "is", "it", "of", "on", "or", "the", "to", "with", "that", "this",
    "which", "you", "your", "will", "can", "may", "than", "then",
}

# Above this Jaccard similarity we flag a near-duplicate.
_DUPLICATE_THRESHOLD = 0.80
# Between containment-overlap and duplicate we flag high similarity.
_HIGH_SIMILARITY_THRESHOLD = 0.60


@dataclass
class SimilarityResult:
    """Similarity of one candidate text against a reference text."""

    jaccard: float = 0.0
    containment: float = 0.0
    overlap_tokens: list[str] = field(default_factory=list)

    @property
    def verdict(self) -> str:
        if self.jaccard >= _DUPLICATE_THRESHOLD:
            return "near-duplicate"
        if self.jaccard >= _HIGH_SIMILARITY_THRESHOLD:
            return "high-similarity"
        if self.jaccard >= 0.4:
            return "similar"
        return "original"


@dataclass
class OriginalityReport:
    """Aggregate originality verdict for an authored assessment."""

    candidate: str = ""
    references: list[str] = field(default_factory=list)
    results: list[SimilarityResult] = field(default_factory=list)

    @property
    def max_jaccard(self) -> float:
        return max((r.jaccard for r in self.results), default=0.0)

    @property
    def original(self) -> bool:
        return self.max_jaccard < _HIGH_SIMILARITY_THRESHOLD

    def as_dict(self) -> dict[str, Any]:
        return {
            "candidate": self.candidate,
            "original": self.original,
            "max_jaccard": round(self.max_jaccard, 4),
            "results": [
                {
                    "reference": reference,
                    "jaccard": round(r.jaccard, 4),
                    "verdict": r.verdict,
                    "overlap_tokens": r.overlap_tokens[:8],
                }
                for reference, r in zip(self.references, self.results)
            ],
        }


def _tokens(text: str) -> list[str]:
    return [
        token
        for token in re.findall(r"[a-z0-9_]+", text.lower())
        if token not in _STOPWORDS and len(token) > 1
    ]


def _jaccard(left: set[str], right: set[str]) -> float:
    if not left and not right:
        return 0.0
    union = left | right
    return len(left & right) / len(union)


def _containment(left: set[str], right: set[str]) -> float:
    if not left:
        return 0.0
    return len(left & right) / len(left)


def tokenize(text: str) -> list[str]:
    """Public tokenizer used by downstream similarity consumers."""
    return _tokens(text)


def jaccard_similarity(left: str, right: str) -> float:
    """Jaccard similarity between two plain-text strings."""
    return _jaccard(set(_tokens(left)), set(_tokens(right)))


def compare_texts(candidate: str, reference: str) -> SimilarityResult:
    """Compare one candidate text against one reference text."""
    candidate_tokens = _tokens(candidate)
    reference_tokens = _tokens(reference)
    candidate_set = set(candidate_tokens)
    reference_set = set(reference_tokens)
    overlap = sorted(candidate_set & reference_set)
    return SimilarityResult(
        jaccard=_jaccard(candidate_set, reference_set),
        containment=_containment(candidate_set, reference_set),
        overlap_tokens=overlap,
    )


def check_originality(candidate: str, references: list[str]) -> OriginalityReport:
    """Compare a candidate against every reference and return a report."""
    refs = list(references)
    results = [compare_texts(candidate, reference) for reference in refs]
    return OriginalityReport(candidate=candidate, references=refs, results=results)


class OriginalityChecker:
    """High-level plagiarism/similarity screening gate."""

    def screen(self, candidate: str, references: list[str]) -> OriginalityReport:
        """Screen ``candidate`` against ``references`` (empty = no risk known)."""
        return check_originality(candidate, list(references))

    def gate(
        self, candidate: str, references: list[str]
    ) -> tuple[bool, OriginalityReport]:
        """Return ``(accepted, report)``; acceptance requires originality."""
        report = check_originality(candidate, list(references))
        return report.original, report
