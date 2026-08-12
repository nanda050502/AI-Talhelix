"""Tests for hidden test engineering and stress test engineering (Phase 4)."""

import pytest

from src.engineering.contracts import HiddenTestSpec, StressTestReport
from src.engineering.execution import reference_expected_output, run_code_output
from src.engineering.stages.hidden_tests import engineer_hidden_tests
from src.engineering.stages.stress_tests import stress_test_reference

_SUM_REF = (
    "def solve():\n"
    "    import sys\n"
    "    data = sys.stdin.read().split()\n"
    "    if not data:\n"
    "        return\n"
    "    n = int(data[0])\n"
    "    nums = [int(x) for x in data[1:1+n]]\n"
    "    print(sum(nums))\n"
    "if __name__ == '__main__':\n"
    "    solve()\n"
)


def _sum_question(title="Array Sum"):
    return {"question_title": title, "question_body": "Sum the integers."}


def test_run_code_output_captures_stdout():
    assert run_code_output(_SUM_REF, "3\n1 2 3") == "6"


def test_reference_expected_output_is_deterministic():
    assert reference_expected_output(_SUM_REF, "4\n1 2 3 4") == "10"


def test_run_code_output_raises_on_crash():
    with pytest.raises(RuntimeError):
        run_code_output("import sys\nsys.exit(1)\n", "0")


def test_hidden_tests_cover_category_matrix():
    specs = engineer_hidden_tests(_sum_question(), _SUM_REF)
    categories = {s.category for s in specs}
    assert "minimum input" in categories
    assert "maximum input" in categories
    assert "boundary value" in categories
    assert "duplicate values" in categories
    assert "sorted data" in categories
    assert "reverse sorted data" in categories
    assert "overflow risk" in categories
    assert "negative values" in categories


def test_hidden_tests_expected_outputs_are_reference_verified():
    specs = engineer_hidden_tests(_sum_question(), _SUM_REF)
    for spec in specs:
        expected = reference_expected_output(_SUM_REF, spec.input)
        assert spec.expectedOutput == expected
        assert spec.explanation.startswith("Hidden test:")


def test_hidden_tests_are_hiddenspec_instances():
    specs = engineer_hidden_tests(_sum_question(), _SUM_REF)
    assert all(isinstance(s, HiddenTestSpec) for s in specs)


def test_hidden_tests_max_input_matches_100000():
    specs = engineer_hidden_tests(_sum_question(), _SUM_REF)
    max_spec = next(s for s in specs if s.category == "maximum input")
    n = int(max_spec.input.split("\n")[0])
    assert n == 100000


def test_stress_report_passes_on_healthy_reference():
    report = stress_test_reference(_SUM_REF, rounds=10, seed=1)
    assert isinstance(report, StressTestReport)
    assert report.rounds == 10
    assert report.passed == 10
    assert report.failed == 0
    assert report.passed_all is True


def test_stress_report_detects_failing_reference():
    broken = "def solve():\n    print()\n" + "if __name__ == '__main__':\n    solve()\n"
    report = stress_test_reference(broken, rounds=5, seed=3)
    assert report.failed > 0
    assert report.passed_all is False
    assert report.notes


def test_stress_report_is_deterministic_with_seed():
    a = stress_test_reference(_SUM_REF, rounds=15, seed=7)
    b = stress_test_reference(_SUM_REF, rounds=15, seed=7)
    assert a.passed == b.passed
    assert a.failed == b.failed
