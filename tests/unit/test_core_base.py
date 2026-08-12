"""Unit tests for the core base primitives."""

from __future__ import annotations

from src.core.base import BaseEntity, TokenUsage, utcnow


def test_utcnow_returns_datetime() -> None:
    assert utcnow().tzinfo is not None


def test_base_entity_global_fields() -> None:
    entity = BaseEntity()
    assert entity.id is None
    assert entity.uuid
    assert entity.version == 1
    assert entity.deleted is False
    assert entity.metadata == {}


def test_base_entity_serialization() -> None:
    entity = BaseEntity(id=5)
    data = entity.model_dump(mode="json")
    assert data["id"] == 5
    assert "uuid" in data


def test_token_usage_counts() -> None:
    usage = TokenUsage(input_tokens=10, output_tokens=5)
    assert usage.total_tokens == 0
    assert usage.cost_estimate is None
