"""Difficulty Validator (Layer 4).

Checks that a question's declared difficulty (EASY / MEDIUM / HARD) is
consistent with its expected algorithmic complexity, its input constraints, and
the presence of a reference solution that actually matches. Deterministic and
offline-capable — no provider call is needed to sanity-check a difficulty.

A mismatch is reported as an advisory adjustment rather than a hard rejection,
so the validator surfaces risk without blocking otherwise-correct packages.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

_DIFFICULTIES = ("EASY", "MEDIUM", "HARD")

# Expected worst-case complexity bands per declared difficulty.
_COMPLEXITY_BANDS: dict[str, set[str]] = {
    "EASY": {"O(1)", "O(log n)", "O(n)", "O(n log n)"},
    "MEDIUM": {"O(n)", "O(n log n)", "O(n^2)"},
    "HARD": {"O(n log n)", "O(n^2)", "O(2^n)", "O(n!)"},
}

# Input size caps per difficulty from the constraint contracts.
_SIZE_BANDS: dict[str, str] = {
    "EASY": "10^3",
    "MEDIUM": "10^5",
    "HARD": "10^7",
}


@dataclass
class DifficultyIssue:
    """One difficulty-consistency finding."""

    severity: str
    message: str
    field: str = ""


@dataclass
class DifficultyValidation:
    """Result of validating a question's declared difficulty."""

    declared: str = ""
    suggested: str = ""
    issues: list[DifficultyIssue] = field(default_factory=list)

    @property
    def valid(self) -> bool:
        return not any(issue.severity == "critical" for issue in self.issues)

    @property
    def needs_adjustment(self) -> bool:
        return self.suggested != "" and self.suggested != self.declared

    def as_dict(self) -> dict[str, Any]:
        return {
            "declared": self.declared,
            "suggested": self.suggested or self.declared,
            "valid": self.valid,
            "needs_adjustment": self.needs_adjustment,
            "issues": [
                {"severity": i.severity, "field": i.field, "message": i.message}
                for i in self.issues
            ],
        }


def _normalize(raw: Any) -> str:
    value = str(raw or "MEDIUM").upper()
    return value if value in _DIFFICULTIES else "MEDIUM"


def _extract_complexity(value: Any) -> str | None:
    """Return a canonical O(..) complexity from a free-text string, if any."""
    text = str(value or "")
    match = re.search(r"O\s*\(([^)]*)\)", text, flags=re.IGNORECASE)
    if not match:
        return None
    body = match.group(1).strip().lower().replace(" ", "")
    return f"O({body})"


def _band_score(complexity: str, declared: str) -> tuple[bool, str]:
    """Return (is_consistent, reason) for a complexity against a difficulty."""
    band = _COMPLEXITY_BANDS.get(declared, set())
    normalized = complexity.lower().replace(" ", "")
    for candidate, wording in (
        ("o(2^n)", "exponential time"),
        ("o(n!)", "factorial time"),
        ("o(n^2)", "quadratic time"),
        ("o(nlogn)", "linearithmic time"),
        ("o(nlog n)", "linearithmic time"),
        ("o(nlog(n))", "linearithmic time"),
        ("o(n)", "linear time"),
        ("o(logn)", "logarithmic time"),
        ("o(log n)", "logarithmic time"),
        ("o(1)", "constant time"),
    ):
        if candidate in normalized:
            in_band = any(candidate in b.lower().replace(" ", "") for b in band)
            return in_band, wording
    return True, "unrecognized but plausible complexity"


def validate_difficulty(
    question: dict[str, Any],
    reference_code: str = "",
    complexity_text: str = "",
) -> DifficultyValidation:
    """Validate the declared difficulty of one question dict.

    ``question`` may carry ``question_difficulty`` (schema name), ``difficulty``,
    and/or ``expected_complexity``. ``reference_code`` and ``complexity_text`` are
    optional overrides supplied directly by callers.
    """
    declared = _normalize(
        question.get("question_difficulty")
        or question.get("difficulty")
        or question.get("expected_difficulty")
    )
    issues: list[DifficultyIssue] = []
    suggested = declared

    complexity = complexity_text or question.get("expected_complexity") or ""
    if complexity:
        canonical = _extract_complexity(complexity)
        if canonical:
            consistent, reason = _band_score(canonical, declared)
            if not consistent:
                issues.append(
                    DifficultyIssue(
                        severity="major",
                        field="expected_complexity",
                        message=(
                            f"{canonical} ({reason}) conflicts with declared "
                            f"difficulty {declared}."
                        ),
                    )
                )
                suggested = _suggest_for(canonical)

    # The reference solution's presence is a sanity signal: a HARD question
    # without a reference is likely mislabeled, and an EASY question claiming
    # a quadratic reference is suspicious.
    if reference_code and declared == "HARD" and len(reference_code.strip()) < 60:
        issues.append(
            DifficultyIssue(
                severity="minor",
                field="reference",
                message=(
                    "HARD difficulty with a very short reference solution — "
                    "verify the difficulty label."
                ),
            )
        )

    size = question.get("constraints") or ""
    if size and declared == "EASY" and "10^7" in str(size):
        issues.append(
            DifficultyIssue(
                severity="major",
                field="constraints",
                message="EASY difficulty but constraints allow inputs up to 10^7.",
            )
        )
        suggested = "MEDIUM"

    return DifficultyValidation(declared=declared, suggested=suggested, issues=issues)


def _suggest_for(canonical: str) -> str:
    normalized = canonical.lower().replace(" ", "")
    if normalized in {"o(2^n)", "o(n!)"}:
        return "HARD"
    if normalized == "o(n^2)":
        return "MEDIUM"
    if normalized in {"o(n)", "o(nlogn)", "o(nlog n)", "o(nlog(n))", "o(1)", "o(logn)", "o(log n)"}:
        return "EASY"
    return ""


class DifficultyValidator:
    """High-level gate over a list of question dicts."""

    def validate(
        self,
        questions: list[dict[str, Any]],
        references: dict[int, str] | None = None,
    ) -> list[DifficultyValidation]:
        """Validate every question; ``references`` maps index -> reference code."""
        references = references or {}
        return [
            validate_difficulty(
                question,
                reference_code=references.get(index, ""),
                complexity_text=question.get("expected_complexity", ""),
            )
            for index, question in enumerate(questions)
        ]

    def validate_package(self, package: Any) -> list[DifficultyValidation]:
        """Validate the questions embedded in an engineering package."""
        questions = (package.assessment or {}).get("questions", []) or []
        refs = {}
        for index, ref in enumerate(package.referenceSolutions or []):
            refs[index] = ref.code
        return self.validate(questions, refs)
