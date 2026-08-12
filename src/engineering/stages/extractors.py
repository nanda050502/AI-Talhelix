"""Deterministic extraction heuristics migrated from the v1 monolith.

These pure functions implement the request-parsing fallbacks that the v1
``GenerationPipeline`` kept inline. They belong to the Acquisition layer:
understanding what a raw request contains before any AI generation runs.
"""

from __future__ import annotations

import re

_QUESTION_COUNT_RE = re.compile(r"(\d+)\s*[-_\s]*(?:question|item|problem|task)", re.IGNORECASE)
_DURATION_RE = re.compile(r"(\d+)\s*(?:minutes|mins|min)", re.IGNORECASE)
_PASSING_RE = re.compile(r"passing\s+score\s*(?:of)?\s*(\d+)%?", re.IGNORECASE)
_PASSING_RE_2 = re.compile(r"(\d+)%\s*(?:passing|score)", re.IGNORECASE)
_TITLE_RE = re.compile(r"Problem\s*(?:\([^)]*\))?\s*[-—:\s]+\s*([^\n]+)", re.IGNORECASE)

_TOPIC_KEYWORDS = [
    "graph",
    "dp",
    "dynamic programming",
    "shortest path",
    "array",
    "string",
    "tree",
    "sorting",
    "binary search",
    "recursion",
    "hash",
]


def extract_question_count(request: str) -> int:
    """Return the number of questions requested, or 0 when unspecified."""
    match = _QUESTION_COUNT_RE.search(request)
    if match:
        return int(match.group(1))
    return 1 if ("problem" in request.lower() and "description:" in request.lower()) else 0


def extract_duration(request: str) -> int:
    """Return requested duration in minutes, or 0 when unspecified."""
    match = _DURATION_RE.search(request)
    return int(match.group(1)) if match else 0


def extract_passing_score(request: str) -> int:
    """Return requested passing score percentage, or 0 when unspecified."""
    match = _PASSING_RE.search(request)
    if not match:
        match = _PASSING_RE_2.search(request)
    return int(match.group(1)) if match else 0


def extract_title_from_request(request: str) -> str:
    """Derive a title from the request when the LLM provides none."""
    title_m = _TITLE_RE.search(request)
    if title_m:
        return title_m.group(1).strip()
    clean = request.strip().rstrip(".")
    if len(clean) > 50:
        return clean[:47] + "..."
    return clean.title() if clean else "Coding Assessment"


def extract_difficulty(request: str) -> str:
    """Infer difficulty from keywords in the request."""
    req_lower = request.lower()
    if "easy" in req_lower or "beginner" in req_lower:
        return "EASY"
    if "hard" in req_lower or "advanced" in req_lower or "senior" in req_lower:
        return "HARD"
    return "MEDIUM"


def extract_languages(request: str) -> list[str]:
    """Infer requested programming languages from the request."""
    req_lower = request.lower()
    langs: list[str] = []
    if "python" in req_lower:
        langs.append("python")
    if "java" in req_lower and "javascript" not in req_lower:
        langs.append("java")
    if "javascript" in req_lower or "js" in req_lower or "node" in req_lower:
        langs.append("javascript")
    if "c++" in req_lower or "cpp" in req_lower:
        langs.append("cpp")
    return langs if langs else ["python", "java", "cpp"]


def extract_topics(request: str) -> list[str]:
    """Infer assessment topics from keywords in the request."""
    req_lower = request.lower()
    topics: list[str] = []
    for word in _TOPIC_KEYWORDS:
        if word in req_lower:
            topics.append(word.title())
    return topics if topics else ["Graphs", "Dynamic Programming"]
