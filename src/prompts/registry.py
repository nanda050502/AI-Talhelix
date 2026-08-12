"""Prompt registry: discovers and indexes Markdown prompt assets.

Prompts are first-class project assets stored as Markdown (never hardcoded in
source). This module treats the ``context/prompts/`` tree as the canonical
prompt library and exposes it through a queryable registry.
"""

from __future__ import annotations

import re
from pathlib import Path

from pydantic import BaseModel, Field

from src.prompts.errors import PromptNotFoundError, PromptParseError

_HEADER_KEYS = (
    "Prompt ID",
    "Prompt Id",
    "Agent",
    "Target Agent",
    "Version",
    "Status",
    "Owner",
    "Component",
)


class PromptSpec(BaseModel):
    """Metadata about a single prompt asset on disk."""

    prompt_id: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    path: Path
    category: str = Field(..., min_length=1)
    agent: str | None = None
    version: str | None = None
    status: str | None = None
    owner: str | None = None

    @property
    def is_parseable(self) -> bool:
        """Return True when the underlying file exists and is non-empty."""
        return self.path.is_file() and self.path.stat().st_size > 0


class PromptRegistry:
    """Indexes every ``*.md`` file under a prompts directory."""

    def __init__(self, prompts_dir: str | Path) -> None:
        self._root = Path(prompts_dir).resolve()
        self._specs: dict[str, PromptSpec] = {}
        self._by_name: dict[str, PromptSpec] = {}
        self._by_category: dict[str, list[PromptSpec]] = {}

    @property
    def root(self) -> Path:
        """Absolute path of the prompt library root."""
        return self._root

    def discover(self) -> list[PromptSpec]:
        """Scan the prompts directory and index all prompt files."""
        self._specs.clear()
        self._by_name.clear()
        self._by_category.clear()
        if not self._root.is_dir():
            return []
        for path in sorted(self._root.rglob("*.md")):
            spec = self._build_spec(path)
            self._specs[spec.prompt_id] = spec
            self._by_name.setdefault(spec.name, spec)
            self._by_category.setdefault(spec.category, []).append(spec)
        return list(self._specs.values())

    def _build_spec(self, path: Path) -> PromptSpec:
        text = _read_text(path)
        header = _parse_header(text)
        category = path.parent.name
        prompt_id = header.get("Prompt ID") or path.stem
        name = path.stem
        return PromptSpec(
            prompt_id=prompt_id,
            name=name,
            path=path,
            category=category,
            agent=header.get("Agent") or header.get("Target Agent"),
            version=header.get("Version"),
            status=header.get("Status"),
            owner=header.get("Owner"),
        )

    def get(self, prompt_id: str) -> PromptSpec:
        """Return the spec for a prompt ID or name, raising if unknown."""
        if prompt_id in self._specs:
            return self._specs[prompt_id]
        if prompt_id in self._by_name:
            return self._by_name[prompt_id]
        raise PromptNotFoundError(f"Prompt not found: {prompt_id}")

    def get_by_name(self, name: str) -> PromptSpec:
        """Return the spec for a prompt filename, raising if unknown."""
        try:
            return self._by_name[name]
        except KeyError as exc:
            raise PromptNotFoundError(f"Prompt name not found: {name}") from exc

    def list_by_category(self, category: str) -> list[PromptSpec]:
        """Return all specs in a category (folder)."""
        return self._by_category.get(category, [])

    def all(self) -> list[PromptSpec]:
        """Return all discovered specs."""
        return list(self._specs.values())

    def categories(self) -> list[str]:
        """Return the distinct prompt categories (folders)."""
        return list(self._by_category)


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise PromptParseError(f"Could not read prompt file {path}: {exc}") from exc


def _parse_header(text: str) -> dict[str, str]:
    """Extract loose key-value metadata from the top of a prompt file.

    Supports both ``Key: value`` and block-style headers where the key and
    value sit on separate lines.
    """
    header: dict[str, str] = {}
    head = text[:4000]
    for key in _HEADER_KEYS:
        escaped = re.escape(key)
        same_line = re.compile(rf"^{escaped}\s*[:.]?\s*(?P<value>.+)$", re.MULTILINE)
        block = re.compile(rf"^{escaped}\s*[:.]?\s*$\s*\n(?P<value>[^\n#]+)", re.MULTILINE)
        for pattern in (same_line, block):
            match = pattern.search(head)
            if match:
                value = match.group("value").strip()
                if value:
                    header[key] = value
                    break
    return header
