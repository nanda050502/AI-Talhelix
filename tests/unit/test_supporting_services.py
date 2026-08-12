"""Tests for the Layer 4 + supporting-services modules.

Covers the Difficulty Validator (T009), Originality Checker (T010), Vector
Layer (T011), Storage Layer (T012), Observability (T013), and Caching (T014).
"""

from __future__ import annotations

import time

from src.cache import TTLCache
from src.observability import Tracer
from src.originality.semantic_similarity import (
    OriginalityChecker,
    compare_texts,
    jaccard_similarity,
)
from src.storage import InMemoryBackend, SessionRepository
from src.validators.difficulty_validator import (
    DifficultyValidator,
    validate_difficulty,
)
from src.vector import VectorStore, cosine_similarity, embed_text


def test_difficulty_valid_linear_for_easy() -> None:
    result = validate_difficulty(
        {"question_difficulty": "EASY", "expected_complexity": "O(n)"}
    )
    assert result.valid is True
    assert result.suggested == "EASY"
    assert result.needs_adjustment is False


def test_difficulty_flags_exponential_as_hard() -> None:
    result = validate_difficulty(
        {"question_difficulty": "EASY", "expected_complexity": "O(2^n)"}
    )
    assert any(issue.severity == "major" for issue in result.issues)
    assert result.suggested == "HARD"
    assert result.needs_adjustment is True


def test_difficulty_flags_linear_as_easy_for_hard() -> None:
    result = validate_difficulty(
        {"question_difficulty": "HARD", "expected_complexity": "O(n)"}
    )
    assert result.suggested == "EASY"


def test_difficulty_medium_stays_medium() -> None:
    result = validate_difficulty(
        {"question_difficulty": "MEDIUM", "expected_complexity": "O(n)"}
    )
    assert result.suggested == "MEDIUM"


def test_difficulty_validator_gate_over_questions() -> None:
    validator = DifficultyValidator()
    questions = [
        {"question_difficulty": "EASY", "expected_complexity": "O(n)"},
        {"question_difficulty": "EASY", "expected_complexity": "O(2^n)"},
    ]
    results = validator.validate(questions)
    assert results[0].valid is True
    assert results[1].suggested == "HARD"


def test_difficulty_normalizes_unknown_declared() -> None:
    result = validate_difficulty({"question_difficulty": "extreme"})
    assert result.declared == "MEDIUM"


def test_similarity_detects_verbatim_copy() -> None:
    text = "given an array return the indices of two numbers that sum to target"
    result = compare_texts(text, text)
    assert result.jaccard == 1.0
    assert result.verdict == "near-duplicate"


def test_similarity_original_texts() -> None:
    text = "given an array return the indices of two numbers that sum to target"
    other = "color a map with four colors so adjacent regions never share"
    result = compare_texts(text, other)
    assert result.jaccard < 0.4
    assert result.verdict == "original"


def test_jaccard_similarity_public_api() -> None:
    assert jaccard_similarity("two sum array", "two sum array") == 1.0
    assert jaccard_similarity("two sum array", "graph color map") == 0.0


def test_originality_checker_gate() -> None:
    checker = OriginalityChecker()
    source = "given an array return the two indices that sum to the target value"
    authored = "given an array return the two indices that sum to the target value"
    report = checker.screen(authored, [source])
    assert report.original is False
    accepted, _ = checker.gate(authored, [source])
    assert accepted is False
    assert report.as_dict()["max_jaccard"] > 0.8


def test_vector_embedding_deterministic_and_normalized() -> None:
    first = embed_text("two sum hash map")
    second = embed_text("two sum hash map")
    assert first == second
    norm = sum(v * v for v in first) ** 0.5
    assert abs(norm - 1.0) < 1e-6


def test_vector_store_retrieval_ranks_relevant_first() -> None:
    store = VectorStore()
    store.add("relevant", "find two numbers that sum to a target value", {"kind": "a"})
    store.add("irrelevant", "color a graph with four colors", {"kind": "b"})
    hits = store.search_text("sum of two numbers to target", top_k=2)
    assert hits[0].id == "relevant"
    assert hits[0].score >= hits[1].score
    assert store.get("relevant") is not None
    assert len(store) == 2


def test_vector_store_upsert_delete_and_json_roundtrip() -> None:
    store = VectorStore()
    store.upsert("q", "graph shortest path", {"n": 1})
    store.upsert("q", "graph shortest path with weights", {"n": 2})
    updated = store.get("q")
    assert updated is not None
    assert updated.payload["n"] == 2
    blob = store.to_json()
    restored = VectorStore.from_json(blob)
    assert len(restored) == 1
    restored_record = restored.get("q")
    assert restored_record is not None
    assert restored_record.payload["n"] == 2
    store.delete("q")
    assert store.get("q") is None


def test_cosine_similarity() -> None:
    vector = embed_text("binary tree")
    assert abs(cosine_similarity(vector, vector) - 1.0) < 1e-6
    assert cosine_similarity([], []) == 0.0


def test_storage_session_save_and_load() -> None:
    repository = SessionRepository()
    repository.save({"questions": 3}, kind="blueprint", session_id="run-1")
    loaded = repository.get("blueprint", "run-1")
    assert loaded is not None
    assert loaded.data["questions"] == 3
    assert loaded.kind == "blueprint"


def test_storage_session_delete_and_list() -> None:
    repository = SessionRepository()
    repository.save({"a": 1}, kind="package", session_id="p1")
    repository.save({"a": 2}, kind="package", session_id="p2")
    assert len(repository.list(kind="package")) == 2
    assert repository.delete("package", "p1") is True
    assert repository.get("package", "p1") is None
    assert repository.delete("package", "p1") is False
    assert len(repository.list(kind="package")) == 1


def test_storage_json_snapshot_roundtrip() -> None:
    import pathlib
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        path = pathlib.Path(tmp) / "sessions.json"
        backend = InMemoryBackend(path)
        SessionRepository(backend).save({"ok": True}, kind="run", session_id="s1")
        backend.save(path)

        reloaded = InMemoryBackend(path)
        record = SessionRepository(reloaded).get("run", "s1")
        assert record is not None
        assert record.data["ok"] is True


def test_observability_tracer_spans() -> None:
    tracer = Tracer()
    with tracer.span("reference", provider="mock"):
        pass
    trace = tracer.get_trace(list(tracer.traces)[0])
    assert trace is not None
    assert trace.status == "OK"
    assert len(trace.spans) == 1
    assert trace.spans[0].name == "reference"
    assert trace.spans[0].attributes["provider"] == "mock"


def test_observability_error_span() -> None:
    tracer = Tracer()
    try:
        with tracer.span("gate"):
            raise RuntimeError("boom")
    except RuntimeError:
        pass
    trace = tracer.get_trace(list(tracer.traces)[0])
    assert trace is not None
    assert trace.status == "ERROR"
    assert trace.spans[0].status == "ERROR"
    assert trace.as_dict()["span_count"] == 1


def test_cache_get_set_delete() -> None:
    cache = TTLCache(default_ttl=60)
    cache.set("key", "value")
    assert cache.get("key") == "value"
    assert cache.exists("key") is True
    assert cache.delete("key") is True
    assert cache.get("key") is None
    assert cache.exists("key") is False


def test_cache_ttl_expiry() -> None:
    cache = TTLCache(default_ttl=0.05)
    cache.set("key", "value")
    assert cache.get("key") == "value"
    time.sleep(0.06)
    assert cache.get("key") is None


def test_cache_get_or_set_and_incr() -> None:
    cache = TTLCache(default_ttl=60)
    calls = []

    def factory() -> int:
        calls.append(1)
        return 42

    assert cache.get_or_set("n", factory) == 42
    assert cache.get_or_set("n", factory) == 42
    assert len(calls) == 1
    cache.set("count", 0)
    assert cache.incr("count") == 1
    assert cache.incr("count", 2) == 3


def test_cache_max_entries_evicts_oldest() -> None:
    cache = TTLCache(default_ttl=60, max_entries=2)
    cache.set("a", 1)
    cache.set("b", 2)
    cache.set("c", 3)
    assert cache.get("a") is None
    assert cache.get("b") == 2
    assert cache.get("c") == 3
