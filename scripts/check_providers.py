"""Probe every configured LLM provider and report readiness.

Usage:  python -m scripts.check_providers [--probe]

Without ``--probe`` it reports which providers have keys configured and which
is selected. With ``--probe`` it issues one real generate call per configured
provider and reports latency / health, so you can verify funding + quota before
relying on a backend.
"""

from __future__ import annotations

import argparse
import sys
import time
from typing import Any

from src.config import Settings, get_settings
from src.providers.base import LLMError, LLMMessage, LLMRequest
from src.providers.factory import create_provider


def _configured_key(settings: Settings, provider: str) -> str:
    mapping = {
        "openrouter": "openrouter_api_key",
        "google": "google_api_key",
        "gemini": "google_api_key",
        "deepseek": "deepseek_api_key",
        "openai": "openai_api_key",
        "anthropic": "anthropic_api_key",
    }
    if provider in ("ollama", "local"):
        return "ollama_base_url"
    return getattr(settings, mapping.get(provider, ""), "") or ""


def _report_row(
    provider: str, configured: bool, detail: str, latency_ms: int | None = None
) -> dict[str, Any]:
    return {
        "provider": provider,
        "configured": configured,
        "detail": detail,
        "latency_ms": latency_ms,
    }


def _probe(provider: str, settings: Settings) -> dict[str, Any]:
    if not _configured_key(settings, provider):
        return _report_row(provider, False, "no API key configured")
    try:
        instance = create_provider(provider=provider, settings=settings)
        start = time.perf_counter()
        response = instance.generate(
            LLMRequest(
                messages=[LLMMessage(role="user", content='Return JSON: {"status":"ok"}')],
                model=_probe_model(provider, settings),
                max_tokens=16,
                response_format="json_object",
            )
        )
        latency = int((time.perf_counter() - start) * 1000)
        return _report_row(provider, True, f"OK ({response.model})", latency)
    except LLMError as exc:
        return _report_row(provider, True, f"FAILED: {exc}")
    except Exception as exc:  # noqa: BLE001
        return _report_row(provider, True, f"ERROR: {exc}")


def _probe_model(provider: str, settings: Settings) -> str:
    """Return a model name appropriate to the provider being probed."""
    models = {
        "gemini": "gemini-3-flash-preview",
        "google": "gemini-3-flash-preview",
        "openrouter": "deepseek/deepseek-chat",
        "deepseek": "deepseek-chat",
        "openai": "gpt-4o-mini",
        "anthropic": "claude-3-5-haiku-latest",
        "ollama": settings.ollama_model,
        "local": settings.ollama_model,
    }
    return models.get(provider, settings.default_model)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", action="store_true", help="issue real generate calls")
    args = parser.parse_args(argv)

    settings = get_settings()
    candidates = ("gemini", "openrouter", "deepseek", "openai", "anthropic", "ollama", "mock")
    rows: list[dict[str, Any]] = []

    if args.probe:
        for provider in candidates:
            if provider in ("mock", "ollama"):
                continue
            rows.append(_probe(provider, settings))
        rows.append(_probe("ollama", settings))
    else:
        for provider in candidates:
            if provider == "mock":
                rows.append(_report_row(provider, True, "deterministic (always available)"))
                continue
            key = _configured_key(settings, provider)
            rows.append(_report_row(provider, bool(key), "key configured" if key else "no API key"))

    rows.append(
        _report_row(
            "selected",
            True,
            f"default_provider={settings.default_provider} model={settings.default_model}",
        )
    )

    for row in rows:
        latency = f" {row['latency_ms']}ms" if row["latency_ms"] is not None else ""
        flag = "  " if row["configured"] else "!!"
        print(f"{flag} {row['provider']:10} {row['detail']}{latency}")

    failed = [r for r in rows if r["configured"] and r["detail"].startswith(("FAILED", "ERROR"))]
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
