"""Tests for V2 validation and package stage (Phase 6)."""

from src.engineering import EngineeringPipeline
from src.engineering.contracts import (
    AcquisitionRecord,
    EngineeringPackage,
    HiddenTestSpec,
    ReferenceSolutionSpec,
    StressTestReport,
)
from src.providers import MockProvider
from src.validators.v2 import validate_engineering_package

_SUM_REF = (
    "def solve():\n"
    "    import sys\n"
    "    data = sys.stdin.read().split()\n"
    "    n = int(data[0])\n"
    "    print(sum(int(x) for x in data[1:1+n]))\n"
    "if __name__ == '__main__':\n"
    "    solve()\n"
)


def _base_package(assessment: dict | None = None) -> EngineeringPackage:
    return EngineeringPackage(
        assessment=assessment
        or {
            "assessment_title": "T",
            "assessment_description": "D",
            "duration_minutes": 60,
            "passing_score": 60,
            "seb_enabled": False,
            "questions": [
                {
                    "question_title": "Sum",
                    "question_difficulty": "easy",
                    "question_marks": 100,
                    "question_tags": ["math"],
                    "description": "Sum the numbers.",
                    "input_format": "N then N ints.",
                    "output_format": "The sum.",
                    "constraints": [],
                    "examples": [],
                    "starter_codes": [{"language": "python", "code": "def solve():\n    pass\n"}],
                    "test_cases": [{"input": "1\\n5", "expected_output": "5"}],
                    "time_limit_ms": 2000,
                    "memory_limit_kb": 256,
                    "max_submissions": 3,
                }
            ],
        },
        acquisitionRecords=[AcquisitionRecord(mode="original")],
        referenceSolutions=[ReferenceSolutionSpec(code=_SUM_REF, verified=True)],
        sampleTestCases=[[]],
        hiddenTestCases=[[HiddenTestSpec(category="boundary", input="1\n0", expectedOutput="0")]],
        stressTestReports=[StressTestReport(rounds=5, passed=5, failed=0, passed_all=True)],
    )


def test_pipeline_emits_engineering_package():
    pipeline = EngineeringPipeline(provider=MockProvider())
    result = pipeline.generate("Create a 2-question Python assessment on Sorting.")
    assert result.success is True
    ep = (result.package or {}).get("engineering_package")
    assert ep is not None
    assert ep["referenceSolutions"]
    assert ep["hiddenTestCases"]
    assert ep["stressTestReports"]
    assert ep["traceability"]["stages"]


def test_pipeline_review_agents_approve_package():
    pipeline = EngineeringPipeline(provider=MockProvider())
    result = pipeline.generate("Create a 2-question Python assessment on Sorting.")
    assert result.success is True
    ep = (result.package or {}).get("engineering_package") or {}
    assessment = ep.get("assessment", {})
    assert assessment.get("review", {}).get("status") == "APPROVED"
    assert assessment.get("engineering_review", {}).get("status") == "APPROVED"
    assert assessment.get("hidden_review", {}).get("status") == "APPROVED"
    ref_reviews = assessment.get("reference_reviews", [])
    assert len(ref_reviews) == 2
    assert all(r.get("status") == "APPROVED" for r in ref_reviews)


def test_valid_engineering_package_is_approved():
    outcome = validate_engineering_package(_base_package())
    assert outcome.approved is True
    assert outcome.status == "APPROVED"
    assert not outcome.critical_errors


def test_missing_reference_solution_is_critical():
    package = _base_package()
    package.referenceSolutions = []
    outcome = validate_engineering_package(package)
    assert outcome.category_scores["reference_solutions"] == 0.0
    assert any("reference" in c.lower() for c in outcome.critical_errors)


def test_unverified_reference_is_critical():
    package = _base_package()
    package.referenceSolutions = [
        ReferenceSolutionSpec(code=_SUM_REF, verified=False)
    ]
    outcome = validate_engineering_package(package)
    assert any("unverified" in c for c in outcome.critical_errors)


def test_missing_hidden_tests_lowers_hidden_score():
    package = _base_package()
    package.hiddenTestCases = [[]]
    outcome = validate_engineering_package(package)
    assert outcome.category_scores["hidden_tests"] < 100.0


def test_stress_failures_are_critical():
    package = _base_package()
    package.stressTestReports = [
        StressTestReport(rounds=5, passed=3, failed=2, passed_all=False)
    ]
    outcome = validate_engineering_package(package)
    assert any("stress" in c.lower() for c in outcome.critical_errors)


def test_empty_package_is_rejected():
    outcome = validate_engineering_package(EngineeringPackage())
    assert outcome.approved is False
    assert outcome.status == "REJECTED"


def test_v2_score_combines_categories():
    outcome = validate_engineering_package(_base_package())
    expected = (
        outcome.category_scores["v1_platform"]
        + outcome.category_scores["reference_solutions"]
        + outcome.category_scores["hidden_tests"]
        + outcome.category_scores["stress_tests"]
    ) / 4
    assert abs(outcome.overall_score - expected) < 1e-6
