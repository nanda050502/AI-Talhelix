"""Originality layer: deterministic plagiarism/similarity screening."""

from src.originality.semantic_similarity import (
    OriginalityChecker,
    OriginalityReport,
    SimilarityResult,
    check_originality,
    compare_texts,
    jaccard_similarity,
    tokenize,
)

__all__ = [
    "OriginalityChecker",
    "OriginalityReport",
    "SimilarityResult",
    "check_originality",
    "compare_texts",
    "jaccard_similarity",
    "tokenize",
]
