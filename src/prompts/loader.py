"""Prompt loader: turns Markdown prompt assets into Prompt domain models."""

from __future__ import annotations

from src.models.prompt import Prompt
from src.prompts.errors import PromptParseError
from src.prompts.registry import PromptRegistry, PromptSpec, _parse_header


def load_prompt(spec: PromptSpec) -> Prompt:
    """Load a prompt file into a ``Prompt`` domain model.

    The full Markdown body becomes the system prompt. Header metadata such as
    owner, version, and status is captured onto the model and its metadata.
    """
    if not spec.is_parseable:
        raise PromptParseError(f"Prompt file is empty or missing: {spec.path}")
    try:
        text = spec.path.read_text(encoding="utf-8")
    except OSError as exc:
        raise PromptParseError(f"Could not read prompt file {spec.path}: {exc}") from exc

    header = _parse_header(text)
    metadata: dict = {
        "prompt_id": spec.prompt_id,
        "category": spec.category,
        "source": str(spec.path),
        "agent": spec.agent,
    }
    metadata.update(header)

    return Prompt(
        name=spec.name,
        owner=spec.owner,
        purpose=header.get("Purpose", ""),
        system_prompt=text,
        prompt_text=text,
        metadata=metadata,
        versions=[],
    )


def load_all(registry: PromptRegistry) -> dict[str, Prompt]:
    """Load every prompt in the registry keyed by prompt ID."""
    return {spec.prompt_id: load_prompt(spec) for spec in registry.all()}
