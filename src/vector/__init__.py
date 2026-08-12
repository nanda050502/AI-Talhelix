"""Vector Layer: embedding + retrieval utilities."""

from src.vector.store import (
    RetrievalHit,
    VectorBackend,
    VectorRecord,
    VectorStore,
    cosine_similarity,
    embed_text,
)

__all__ = [
    "RetrievalHit",
    "VectorBackend",
    "VectorRecord",
    "VectorStore",
    "cosine_similarity",
    "embed_text",
]
