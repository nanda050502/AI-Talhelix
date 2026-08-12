"""Local Ollama provider.

Talks to a locally-running Ollama instance (``http://localhost:11434``) over its
native ``/api/chat`` HTTP endpoint, so the backend AI keeps producing structured
JSON even when hosted model quota is exhausted. The import of ``requests`` is
deferred so the platform still imports cleanly without it installed.
"""

from __future__ import annotations

import json
import time
from typing import Any

from src.core.base import TokenUsage
from src.core.constants import ProviderName
from src.providers.base import AIProvider, LLMError, LLMRequest, LLMResponse

DEFAULT_OLLAMA_URL = "http://localhost:11434"


def _strip_json_fences(text: str) -> str:
    """Remove a surrounding markdown code fence from a model answer.

    Local models frequently wrap their JSON in ```json ... ``` fences; stripping
    them keeps every downstream parser (which expects a bare JSON object) happy.
    """
    stripped = text.strip()
    if stripped.startswith("```"):
        lines = stripped.splitlines()
        if lines and lines[0].lstrip("`").strip().lower() in ("", "json"):
            rest = "\n".join(lines[1:])
            if rest.endswith("```"):
                rest = rest[:-3]
            return rest.strip()
    return stripped


class OllamaProvider(AIProvider):
    """Provider wrapper for a local Ollama model."""

    name = ProviderName.OLLAMA

    def __init__(
        self,
        base_url: str = DEFAULT_OLLAMA_URL,
        model: str = "qwen2.5:7b-instruct",
        request_timeout_seconds: float = 120.0,
    ) -> None:
        self._base_url = (base_url or DEFAULT_OLLAMA_URL).rstrip("/")
        self._model = model
        self._timeout = request_timeout_seconds
        try:
            import requests  # type: ignore[import-not-found]
        except ImportError as exc:  # pragma: no cover
            raise LLMError("requests package is not installed") from exc
        self._http = requests

    def _chat_endpoint(self) -> str:
        return f"{self._base_url}/api/chat"

    def _health_ping(self) -> bool:
        try:
            self._http.get(f"{self._base_url}/api/tags", timeout=5)
            return True
        except Exception:  # noqa: BLE001
            return False

    def generate(self, request: LLMRequest) -> LLMResponse:
        start = time.perf_counter()
        if not self._health_ping():
            raise LLMError(
                f"Ollama is not reachable at {self._base_url} — start it with `ollama serve`"
            )
        payload = {
            "model": request.model or self._model,
            "messages": [
                {"role": m.role, "content": m.content} for m in request.messages if m.content
            ],
            "stream": False,
            "options": {
                "temperature": request.temperature,
            },
        }
        if request.response_format == "json_object":
            payload["format"] = "json"
        if request.max_tokens:
            payload["options"]["num_predict"] = request.max_tokens

        try:
            response = self._http.post(
                self._chat_endpoint(),
                json=payload,
                timeout=self._timeout,
            )
            response.raise_for_status()
            data: dict[str, Any] = response.json()
        except LLMError:
            raise
        except Exception as exc:  # noqa: BLE001
            raise LLMError(f"Ollama generate failed: {exc}") from exc

        elapsed_ms = int((time.perf_counter() - start) * 1000)
        content = (data.get("message") or {}).get("content", "") or ""
        if request.response_format == "json_object":
            content = _strip_json_fences(content)
            try:
                json.loads(content)
            except (json.JSONDecodeError, TypeError):
                raise LLMError(f"Ollama returned invalid JSON: {content[:200]}")

        done_reason = data.get("done_reason") or ""
        prompt_eval = data.get("prompt_eval_count") or 0
        eval_count = data.get("eval_count") or 0
        return LLMResponse(
            content=content,
            provider=self.name,
            model=payload["model"],
            usage=TokenUsage(
                input_tokens=int(prompt_eval),
                output_tokens=int(eval_count),
                total_tokens=int(prompt_eval) + int(eval_count),
            ),
            latency_ms=elapsed_ms,
            finish_reason="stop" if done_reason == "stop" else done_reason or "stop",
            raw=data,
        )

    def health(self) -> dict[str, Any]:
        return {
            "provider": self.name.value,
            "healthy": self._health_ping(),
            "model": self._model,
            "base_url": self._base_url,
        }
