"""Tests for engineering review agents (Phase 7.2)."""

from src.engineering.contracts import (
    EngineeringPackage,
    HiddenTestSpec,
    ReferenceSolutionSpec,
    StressTestReport,
)
from src.generators.review import (
    EngineeringReviewAgent,
    HiddenTestReviewAgent,
    ReferenceSolutionReviewAgent,
)

_SUM_REF = "def solve():\n    print(sum(int(x) for x in input().split()))\n"


def _package() -> EngineeringPackage:
    return EngineeringPackage(
        assessment={"questions": [{"question_title": "Sum"}]},
        referenceSolutions=[ReferenceSolutionSpec(code=_SUM_REF, verified=True)],
        hiddenTestCases=[
            [
                HiddenTestSpec(category="min", input="1\n0", expectedOutput="0"),
                HiddenTestSpec(category="max", input="2\n1 2", expectedOutput="3"),
                HiddenTestSpec(category="dup", input="3\n1 1 1", expectedOutput="3"),
            ]
        ],
        stressTestReports=[
            StressTestReport(rounds=5, passed=5, failed=0, passed_all=True)
        ],
    )


def test_engineering_review_approves_complete_package():
    verdict = EngineeringReviewAgent.deterministic(_package())
    assert verdict["status"] == "APPROVED"
    assert verdict["findings"] == []


def test_engineering_review_flags_missing_reference():
    package = _package()
    package.referenceSolutions = []
    verdict = EngineeringReviewAgent.deterministic(package)
    assert verdict["status"] == "NEEDS_REVISION"
    assert any("reference" in f.lower() for f in verdict["findings"])


def test_engineering_review_flags_unverified_reference():
    package = _package()
    package.referenceSolutions = [ReferenceSolutionSpec(code=_SUM_REF, verified=False)]
    verdict = EngineeringReviewAgent.deterministic(package)
    assert verdict["status"] == "NEEDS_REVISION"
    assert any("unverified" in f.lower() for f in verdict["findings"])


def test_engineering_review_flags_missing_hidden_tests():
    package = _package()
    package.hiddenTestCases = [[]]
    verdict = EngineeringReviewAgent.deterministic(package)
    assert verdict["status"] == "NEEDS_REVISION"
    assert any("hidden" in f.lower() for f in verdict["findings"])


def test_engineering_review_flags_stress_failures():
    package = _package()
    package.stressTestReports = [
        StressTestReport(rounds=3, passed=1, failed=2, passed_all=False)
    ]
    verdict = EngineeringReviewAgent.deterministic(package)
    assert verdict["status"] == "NEEDS_REVISION"
    assert any("stress" in f.lower() for f in verdict["findings"])


def test_reference_review_approves_verified_solution():
    verdict = ReferenceSolutionReviewAgent.deterministic(
        ReferenceSolutionSpec(code=_SUM_REF, verified=True)
    )
    assert verdict["status"] == "APPROVED"


def test_reference_review_flags_empty_solution():
    verdict = ReferenceSolutionReviewAgent.deterministic(
        ReferenceSolutionSpec(code="", verified=True)
    )
    assert verdict["status"] == "NEEDS_REVISION"


def test_hidden_review_reports_category_coverage():
    verdict = HiddenTestReviewAgent.deterministic(_package().hiddenTestCases)
    assert verdict["status"] == "APPROVED"
    assert verdict["categoriesCovered"] >= 3


def test_hidden_review_flags_sparse_matrix():
    matrix = [[HiddenTestSpec(category="min", input="1\n0", expectedOutput="0")]]
    verdict = HiddenTestReviewAgent.deterministic(matrix)
    assert verdict["status"] == "NEEDS_REVISION"


def test_hidden_review_flags_missing_expected_output():
    matrix = [
        [
            HiddenTestSpec(category="a", input="1", expectedOutput="x"),
            HiddenTestSpec(category="b", input="2", expectedOutput=""),
            HiddenTestSpec(category="c", input="3", expectedOutput="y"),
        ]
    ]
    verdict = HiddenTestReviewAgent.deterministic(matrix)
    assert verdict["status"] == "NEEDS_REVISION"
