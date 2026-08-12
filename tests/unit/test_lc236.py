"""End-to-end regression tests for the three-model pipeline.

P0: the user references a specific LeetCode problem (LC 236 — Lowest Common
Ancestor of a Binary Tree) and the pipeline must produce a faithful assessment
of THAT problem — title, statement, examples, verified reference, and real
test cases — not generic sum content.
"""

from __future__ import annotations

from src.engineering.pipeline import EngineeringPipeline, PipelineResult
from src.engineering.problems import lookup_problem
from src.engineering.stages.reference import _build_lca_reference, verify_reference
from src.providers import MockProvider

LCA_REQUEST = (
    "Generate a coding assessment for LeetCode problem 236: "
    "Lowest Common Ancestor of a Binary Tree."
)


def _run(request: str) -> "PipelineResult":
    pipeline = EngineeringPipeline(provider=MockProvider())
    result = pipeline.generate(request)
    assert result.success is True, result.error
    return result


def test_lookup_problem_resolves_lc236() -> None:
    profile = lookup_problem(LCA_REQUEST)
    assert profile is not None
    assert profile["id"] == "236"
    assert "Lowest Common Ancestor" in profile["title"]


def test_lookup_problem_does_not_guess_unknown_problems() -> None:
    assert lookup_problem("Create a 3-question assessment on Sorting.") is None
    assert lookup_problem("Summarize the pipeline design.") is None


def test_lca_reference_passes_real_examples() -> None:
    profile = lookup_problem(LCA_REQUEST)
    assert profile is not None
    samples = [
        {
            "input": ex["input"],
            "expected_output": ex["output"],
            "is_sample": True,
        }
        for ex in profile["examples"]
    ]
    assert verify_reference(_build_lca_reference(), samples) is True


def test_pipeline_produces_faithful_lc236_assessment() -> None:
    pipeline = EngineeringPipeline(provider=MockProvider())
    result = pipeline.generate(LCA_REQUEST)
    assert result.success is True, result.error

    package = result.package
    assert package is not None
    questions = package.get("questions") or []
    assert len(questions) == 1

    q = questions[0]
    assert "Lowest Common Ancestor" in q["question_title"]

    ref = q.get("reference_solution") or {}
    assert ref.get("verified") is True

    examples = q.get("examples") or []
    assert len(examples) >= 2
    assert examples[0]["output"] == "3"

    test_cases = q.get("test_cases") or []
    assert len(test_cases) >= 4
    sample_cases = [tc for tc in test_cases if tc.get("is_sample")]
    assert sample_cases, "sample cases must be present"

    hidden = q.get("hidden_tests") or []
    assert hidden, "hidden tests must be present"


def test_pipeline_lc236_package_executes_sample_cases() -> None:
    """The generated sample test cases must be executable by the reference."""
    from src.validators import evaluate_python_code

    pipeline = EngineeringPipeline(provider=MockProvider())
    result = pipeline.generate(LCA_REQUEST)
    assert result.success is True

    q = (result.package or {}).get("questions")
    assert q, "questions must be present"
    ref_code = q[0]["reference_solution"]["code"]
    samples = [
        {
            "input": tc["input"],
            "expected_output": tc["expected_output"],
            "is_sample": True,
        }
        for tc in q[0]["test_cases"]
        if tc.get("is_sample")
    ]
    summary = evaluate_python_code(ref_code, samples)
    assert summary.passed_cases == len(samples)


def test_pipeline_three_question_request_still_generates_three() -> None:
    """Non-problem requests must not be collapsed to a single question."""
    result = _run(
        "Create a 3-question Python assessment on Trees, Graphs, and Hash Tables."
    )
    questions = (result.package or {}).get("questions") or []
    assert len(questions) == 3
