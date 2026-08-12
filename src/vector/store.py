"""Vector Layer (SUPPORTING SERVICES).

Deterministic, offline-capable embedding and retrieval. ``embed_text`` builds a
fixed-dimension bag-of-tokens hashing embedding using only the standard library
— no external model and no network. ``VectorStore`` is an in-memory store with
cosine retrieval, upsert, delete, and JSON persistence so pipelines can index
knowledge profiles without standing up pgvector / Qdrant / Pinecone.

External backends (pgvector, Qdrant, Pinecone) are documented integration points
implemented behind the same ``VectorBackend`` protocol.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import time
from dataclasses import dataclass, field
from typing import Any, Protocol

_DEFAULT_DIM = 384
_STOPWORDS = {
    "the", "a", "an", "of", "to", "and", "in", "for", "on", "with", "is",
    "are", "was", "were", "be", "been", "at", "by", "or", "as", "that", "this",
}


def _tokens(text: str) -> list[str]:
    return [
        token
        for token in re.findall(r"[a-z0-9_]+", text.lower())
        if token not in _STOPWORDS and len(token) > 1
    ]


def _hash_bucket(token: str, dimensions: int) -> int:
    digest = hashlib.sha256(token.encode("utf-8")).digest()
    return int.from_bytes(digest[:4], "big") % dimensions


def embed_text(text: str, dimensions: int = _DEFAULT_DIM) -> list[float]:
    """Build a fixed-dimension hashing embedding for ``text``.

    Each token maps to one dimension via a SHA-256 hash; the vector is the
    normalized term-frequency vector. Deterministic across runs and machines.
    """
    tokens = _tokens(text)
    vector = [0.0] * dimensions
    for token in tokens:
        vector[_hash_bucket(token, dimensions)] += 1.0
    norm = math.sqrt(sum(value * value for value in vector))
    if norm > 0:
        vector = [value / norm for value in vector]
    return vector


def cosine_similarity(left: list[float], right: list[float]) -> float:
    """Cosine similarity between two equal-length vectors."""
    if len(left) != len(right):
        raise ValueError("vectors must share the same dimension")
    if not left:
        return 0.0
    dot = sum(a * b for a, b in zip(left, right))
    norm_left = math.sqrt(sum(a * a for a in left))
    norm_right = math.sqrt(sum(b * b for b in right))
    if norm_left == 0 or norm_right == 0:
        return 0.0
    return dot / (norm_left * norm_right)


@dataclass
class VectorRecord:
    """One indexed item with its embedding."""

    id: str
    payload: dict[str, Any]
    vector: list[float]
    created_at: float = field(default_factory=time.time)


@dataclass
class RetrievalHit:
    """A retrieved item and its similarity score."""

    id: str
    payload: dict[str, Any]
    score: float


class VectorBackend(Protocol):
    """Storage backend contract (in-memory now, external later)."""

    def upsert(self, record: VectorRecord) -> None: ...

    def delete(self, item_id: str) -> None: ...

    def search(self, vector: list[float], top_k: int = 5) -> list[RetrievalHit]: ...


class VectorStore:
    """In-memory vector store with cosine retrieval and JSON persistence."""

    def __init__(self, dimensions: int = _DEFAULT_DIM) -> None:
        self.dimensions = dimensions
        self._records: dict[str, VectorRecord] = {}

    def add(
        self, item_id: str, text: str, payload: dict[str, Any] | None = None
    ) -> VectorRecord:
        """Embed ``text`` and store it under ``item_id``."""
        return self.upsert(item_id, text, payload or {})

    def upsert(
        self, item_id: str, text: str, payload: dict[str, Any] | None = None
    ) -> VectorRecord:
        """Embed ``text`` and insert/replace the record for ``item_id``."""
        record = VectorRecord(
            id=item_id,
            payload=payload or {},
            vector=embed_text(text, self.dimensions),
        )
        self._records[item_id] = record
        return record

    def delete(self, item_id: str) -> None:
        """Remove the record for ``item_id``, if present."""
        self._records.pop(item_id, None)

    def get(self, item_id: str) -> VectorRecord | None:
        """Return the record for ``item_id``, or None."""
        return self._records.get(item_id)

    def search(self, vector: list[float], top_k: int = 5) -> list[RetrievalHit]:
        """Return the top-k records by cosine similarity to ``vector``."""
        scored = sorted(
            (
                RetrievalHit(
                    id=record.id,
                    payload=record.payload,
                    score=cosine_similarity(vector, record.vector),
                )
                for record in self._records.values()
            ),
            key=lambda hit: hit.score,
            reverse=True,
        )
        return scored[:top_k]

    def search_text(self, query: str, top_k: int = 5) -> list[RetrievalHit]:
        """Embed ``query`` and retrieve the nearest records."""
        return self.search(embed_text(query, self.dimensions), top_k=top_k)

    def __len__(self) -> int:
        return len(self._records)

    def to_json(self) -> str:
        """Serialize the store for persistence."""
        return json.dumps(
            {
                "dimensions": self.dimensions,
                "records": [
                    {
                        "id": record.id,
                        "payload": record.payload,
                        "vector": record.vector,
                        "created_at": record.created_at,
                    }
                    for record in self._records.values()
                ],
            }
        )

    @classmethod
    def from_json(cls, data: str) -> "VectorStore":
        """Rebuild a store from ``to_json`` output."""
        payload = json.loads(data)
        store = cls(dimensions=int(payload.get("dimensions", _DEFAULT_DIM)))
        for record in payload.get("records", []):
            item = VectorRecord(
                id=record["id"],
                payload=record.get("payload", {}),
                vector=[float(v) for v in record["vector"]],
                created_at=float(record.get("created_at", time.time())),
            )
            store._records[item.id] = item
        return store
