"""Caching (SUPPORTING SERVICES).

A small TTL cache with a Redis-like interface: ``get``, ``set``, ``delete``,
``exists``, ``incr``. Entries expire lazily on read and are pruned eagerly on
write, so memory stays bounded by ``max_entries``. Pure standard library — no
Redis server required, which keeps pipelines runnable offline.
"""

from __future__ import annotations

import threading
import time
from typing import Any, Callable


def _now() -> float:
    return time.monotonic()


class TTLCache:
    """Thread-safe in-memory cache with per-entry TTL and size bound."""

    def __init__(self, default_ttl: float = 300.0, max_entries: int = 10_000) -> None:
        self.default_ttl = default_ttl
        self.max_entries = max_entries
        self._data: dict[str, tuple[Any, float, float]] = {}
        self._lock = threading.RLock()

    def _expired(self, entry: tuple[Any, float, float]) -> bool:
        _, expires_at, _ = entry
        return _now() > expires_at

    def _purge(self) -> None:
        for key in [key for key, entry in self._data.items() if self._expired(entry)]:
            del self._data[key]

    def get(self, key: str, default: Any = None) -> Any:
        """Return the cached value, or ``default`` when missing/expired."""
        with self._lock:
            entry = self._data.get(key)
            if entry is None or self._expired(entry):
                self._data.pop(key, None)
                return default
            return entry[0]

    def set(self, key: str, value: Any, ttl: float | None = None) -> None:
        """Store ``value`` under ``key`` for ``ttl`` seconds (default TTL)."""
        expires_at = _now() + (self.default_ttl if ttl is None else ttl)
        with self._lock:
            self._purge()
            if key not in self._data and len(self._data) >= self.max_entries:
                oldest = min(self._data, key=lambda k: self._data[k][1])
                del self._data[oldest]
            self._data[key] = (value, expires_at, _now())

    def get_or_set(
        self,
        key: str,
        factory: Callable[[], Any],
        ttl: float | None = None,
    ) -> Any:
        """Return the cached value or compute it via ``factory`` and cache it."""
        value = self.get(key)
        if value is not None:
            return value
        value = factory()
        self.set(key, value, ttl)
        return value

    def delete(self, key: str) -> bool:
        """Remove ``key``; returns True when it existed."""
        with self._lock:
            return self._data.pop(key, None) is not None

    def exists(self, key: str) -> bool:
        """True when ``key`` holds an unexpired value."""
        return self.get(key, default=_MISSING) is not _MISSING

    def incr(self, key: str, delta: int = 1) -> int:
        """Atomically increment the numeric value at ``key``."""
        with self._lock:
            current = self.get(key, default=0)
            if not isinstance(current, int):
                raise TypeError("incr requires an integer cache value")
            self.set(key, current + delta)
            return current + delta

    def __len__(self) -> int:
        with self._lock:
            self._purge()
            return len(self._data)


_MISSING = object()


class Cache:
    """Convenience facade with the same API as ``TTLCache``."""

    def __init__(self, default_ttl: float = 300.0, max_entries: int = 10_000) -> None:
        self.ttl = default_ttl
        self._cache = TTLCache(default_ttl=default_ttl, max_entries=max_entries)

    def get(self, key: str, default: Any = None) -> Any:
        return self._cache.get(key, default)

    def set(self, key: str, value: Any, ttl: float | None = None) -> None:
        self._cache.set(key, value, ttl if ttl is not None else self.ttl)

    def delete(self, key: str) -> bool:
        return self._cache.delete(key)

    def exists(self, key: str) -> bool:
        return self._cache.exists(key)

    def get_or_set(self, key: str, factory: Callable[[], Any]) -> Any:
        return self._cache.get_or_set(key, factory)
