"""Google Gemini provider wrapper."""

from __future__ import annotations

from src.core.constants import ProviderName
from src.providers.gemini import GeminiProvider


class GoogleProvider(GeminiProvider):
    """Provider wrapper for Google Gemini models."""

    name = ProviderName.GOOGLE
