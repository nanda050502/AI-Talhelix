"""Prompt engine errors."""


class PromptError(Exception):
    """Base error for the prompt engine."""


class PromptNotFoundError(PromptError):
    """Raised when a prompt cannot be located."""


class PromptParseError(PromptError):
    """Raised when a prompt file cannot be parsed."""


class PromptRenderError(PromptError):
    """Raised when prompt rendering fails (e.g. missing variable)."""
