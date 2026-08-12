"""Package stage.

Owns exactly one artifact: the complete ``EngineeringPackage``. It collects
every artifact produced and verified by the engineering lifecycle into a single
deliverable that carries the platform-compatible assessment JSON alongside the
acquisition records, reference solutions, hidden/stress test engineering, and
stage traceability.
"""

from __future__ import annotations

from src.engineering.contracts import (
    AcquisitionRecord,
    ComplexitySpec,
    EngineeringPackage,
    EngineeringTraceability,
    HiddenTestSpec,
    QualityScore,
    StageTrace,
    StressTestReport,
    ValidationReport,
)
from src.engineering.stages.base import EngineeringStage, StageContext


def _as_list(value: list | None) -> list:
    return value or []


def _as_records(value: list | None) -> list[AcquisitionRecord]:
    records: list[AcquisitionRecord] = []
    for item in value or []:
        if isinstance(item, AcquisitionRecord):
            records.append(item)
        elif isinstance(item, dict):
            records.append(AcquisitionRecord(**item))
    return records


def _as_stress(value: list | None) -> list[StressTestReport]:
    reports: list[StressTestReport] = []
    for item in value or []:
        if isinstance(item, StressTestReport):
            reports.append(item)
        elif isinstance(item, dict):
            reports.append(StressTestReport(**item))
    return reports


def _as_hidden_matrix(value: list | None) -> list[list[HiddenTestSpec]]:
    matrix: list[list[HiddenTestSpec]] = []
    for specs in value or []:
        row: list[HiddenTestSpec] = []
        for spec in specs or []:
            if isinstance(spec, HiddenTestSpec):
                row.append(spec)
            elif isinstance(spec, dict):
                row.append(HiddenTestSpec(**spec))
        matrix.append(row)
    return matrix


def _as_complexity(questions: list[dict]) -> list[ComplexitySpec]:
    """Project each question's finalized algorithm selection into a complexity spec."""
    specs: list[ComplexitySpec] = []
    for question in questions:
        selection = question.get("algorithm") or {}
        if not isinstance(selection, dict):
            specs.append(ComplexitySpec())
            continue
        specs.append(
            ComplexitySpec(
                timeBest="",
                timeAverage=selection.get("complexity") or "",
                timeWorst="",
                space="",
                reasoning=selection.get("approach") or "",
            )
        )
    return specs


class PackageStage(EngineeringStage):
    """Assemble the engineering artifacts into a single package."""

    name = "package"

    def run(self, context: StageContext) -> None:
        questions: list[dict] = context.artifacts.get("questions", []) or []

        records = _as_records(context.artifacts.get("acquisition_records"))
        refs = _as_list(context.artifacts.get("reference_solutions"))
        stress = _as_stress(context.artifacts.get("stress_reports"))
        hidden_cases = _as_hidden_matrix(context.artifacts.get("hidden_tests"))
        traces = [StageTrace(**t) for t in _as_list(context.artifacts.get("stage_traces"))]

        sample_cases: list[list[HiddenTestSpec]] = []
        for q in questions:
            samples: list[HiddenTestSpec] = []
            for example in q.get("examples", []) or []:
                if isinstance(example, dict):
                    samples.append(
                        HiddenTestSpec(
                            category="sample",
                            input=example.get("input", ""),
                            expectedOutput=example.get("output", ""),
                            explanation=example.get("explanation", ""),
                        )
                    )
            sample_cases.append(samples)

        traceability = EngineeringTraceability(
            acquisitionMode=context.artifacts.get("acquisition_mode") or "hybrid",
            stages=traces,
        )

        package = EngineeringPackage(
            assessment=context.artifacts.get("package") or {},
            acquisitionRecords=records,
            referenceSolutions=refs,
            complexityAnalysis=_as_complexity(questions),
            sampleTestCases=sample_cases,
            hiddenTestCases=hidden_cases,
            stressTestReports=stress,
            validationReports=[ValidationReport(status="PENDING")],
            qualityScores=[QualityScore()],
            traceability=traceability,
        )
        package.assessment["review"] = context.artifacts.get("review") or {}
        package.assessment["engineering_review"] = context.artifacts.get("engineering_review") or {}
        package.assessment["hidden_review"] = context.artifacts.get("hidden_review") or {}
        package.assessment["reference_reviews"] = context.artifacts.get("reference_reviews") or []
        self._attach_validation(package)
        context.artifacts["engineering_package"] = package

    def _attach_validation(self, package: EngineeringPackage) -> None:
        """Write the real V2 validation outcome back into the package.

        Without this the package's ``validationReports`` and ``qualityScores``
        stay placeholders (PENDING / empty), even though the validator ran.
        The package is the deliverable, so it should describe itself.
        """
        from src.validators.v2 import validate_engineering_package

        if not package.assessment:
            return
        try:
            outcome = validate_engineering_package(package)
        except Exception:
            return
        package.qualityScores = [
            QualityScore(overall=outcome.overall_score, categories=outcome.category_scores)
        ]
        package.validationReports = [
            ValidationReport(
                status=outcome.status,
                overallScore=outcome.overall_score,
                criticalErrors=outcome.critical_errors,
                majorErrors=outcome.major_errors,
                minorSuggestions=outcome.minor_suggestions,
            )
        ]
