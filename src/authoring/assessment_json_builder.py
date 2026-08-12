"""Assessment JSON Builder (Layer 3).

Assembles the final platform-compatible assessment JSON from the authoring
generators and engineering artifacts. It owns the **full contract**: every root
and per-question field the platform schema requires is produced, and the result
is self-validated with the deterministic schema validator before it is returned
(``valid`` must be true for a build to be accepted).
"""

from __future__ import annotations

from typing import Any

from src.validators import SchemaResult, validate_schema

_DEFAULT_STARTER = (
    "import sys\n"
    "def main() -> None:\n"
    "    data = sys.stdin.read().split()\n"
    "    if not data:\n"
    "        return\n"
    "    # TODO: implement the solution here.\n"
    "if __name__ == '__main__':\n"
    "    main()\n"
)


class AssessmentJsonBuilder:
    """Produce a complete, schema-valid assessment document."""

    def build(
        self,
        assessment_title: str = "Coding Assessment",
        assessment_description: str = "A generative coding assessment.",
        duration_minutes: int = 60,
        passing_score: int = 60,
        seb_enabled: bool = False,
        questions: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Assemble the document from per-question inputs.

        Each question input may carry: ``question_title``, ``difficulty``,
        ``marks``, ``tags``, ``description``, ``input_format``,
        ``output_format``, ``constraints``, ``examples``, ``starter_codes``,
        ``test_cases``, ``time_limit_ms``, ``memory_limit_kb``,
        ``max_submissions``. Missing pieces are filled with safe defaults so
        the schema contract always holds.
        """
        built_questions = [self._question(input_q) for input_q in (questions or [])]
        document = {
            "assessment_title": assessment_title,
            "assessment_description": assessment_description,
            "duration_minutes": int(duration_minutes) or 60,
            "passing_score": int(passing_score) or 60,
            "seb_enabled": bool(seb_enabled),
            "questions": built_questions,
        }
        result = self.validate(document)
        if not result.valid:
            raise ValueError("assessment document failed schema validation: " + "; ".join(result.errors))
        return document

    @staticmethod
    def _question(input_q: dict[str, Any]) -> dict[str, Any]:
        """Normalize one question input into the full schema contract."""
        starter_codes = input_q.get("starter_codes") or [
            {"language": "python", "code": input_q.get("starter_code") or _DEFAULT_STARTER}
        ]
        return {
            "question_title": input_q.get("question_title") or "Untitled Question",
            "question_difficulty": str(input_q.get("difficulty") or "MEDIUM").upper(),
            "question_marks": float(input_q.get("marks") or 0.0),
            "question_tags": list(input_q.get("tags") or ["coding"]),
            "description": input_q.get("description") or "Solve the problem within the stated contract.",
            "input_format": input_q.get("input_format") or "Standard input.",
            "output_format": input_q.get("output_format") or "Standard output.",
            "constraints": list(input_q.get("constraints") or ["1 <= N <= 10^5"]),
            "examples": list(input_q.get("examples") or []),
            "starter_codes": starter_codes,
            "test_cases": list(input_q.get("test_cases") or []),
            "time_limit_ms": int(input_q.get("time_limit_ms") or 3000),
            "memory_limit_kb": int(input_q.get("memory_limit_kb") or 262144),
            "max_submissions": int(input_q.get("max_submissions") or 3),
        }

    @staticmethod
    def validate(data: dict[str, Any]) -> SchemaResult:
        """Validate a document against the platform schema (deterministic)."""
        return validate_schema(data)

    @staticmethod
    def from_package(package: dict[str, Any]) -> dict[str, Any]:
        """Build a schema-valid document from an ``EngineeringPackage``.

        The engineering package already carries per-question artifacts
        (reference solutions, test cases, hidden tests); this projection keeps
        the platform-facing document stable and complete.
        """
        questions = package.get("questions") or []
        built = [AssessmentJsonBuilder._question(q) for q in questions]
        return {
            "assessment_title": package.get("assessment_title") or "Coding Assessment",
            "assessment_description": package.get("assessment_description")
            or "A generative coding assessment.",
            "duration_minutes": int(package.get("duration_minutes") or 60),
            "passing_score": int(package.get("passing_score") or 60),
            "seb_enabled": bool(package.get("seb_enabled", False)),
            "questions": built,
        }
