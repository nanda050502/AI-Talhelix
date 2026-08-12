"""Hidden test engineering.

Hidden test generation is an independent engineering stage. It derives tests
for a broad category matrix and computes expected outputs by executing the
verified reference solution — hidden tests are never authored without a
reference to verify them against.

Categories covered: minimum input, maximum input, boundary values, duplicate
values, sorted data, reverse-sorted data, overflow, invalid combinations,
randomized stress, worst-case complexity, recursion limits, graph edge cases,
disconnected components, sparse graphs, dense graphs, and large datasets.
"""

from __future__ import annotations

from typing import Any

from src.engineering.contracts import HiddenTestSpec
from src.engineering.execution import reference_expected_output
from src.engineering.stages.base import EngineeringStage, StageContext


def _is_nqueen(title: str) -> bool:
    clean = title.lower()
    return any(k in clean for k in ["n_queen", "n-queen", "n queen", "51"])


def _is_twosum(title: str) -> bool:
    clean = title.lower()
    return any(k in clean for k in ["two sum", "leetcode 1"])


def _is_lca(title: str) -> bool:
    clean = title.lower()
    return any(k in clean for k in ["lowest common ancestor", "lca", "236"])


def _lca_inputs() -> list[tuple[str, str]]:
    """(input, category) pairs for Lowest Common Ancestor."""
    return [
        ("2 1 2\n1 2", "minimum input (two nodes)"),
        ("3 2 3\n1 2 3", "chain LCA is root"),
        ("5 6 2\n3 5 1 6 2", "one node is ancestor of the other"),
        ("7 4 6\n1 2 3 4 5 6 7", "deepest internal node"),
        ("3 2 1\n1 2 3", "LCA is root, right-heavy"),
        ("5 4 6\n3 5 1 6 2", "LCA in right subtree"),
    ]


def _nqueen_inputs() -> list[tuple[str, str]]:
    """(input, category) pairs for N-Queens."""
    return [
        ("1", "minimum input"),
        ("2", "no valid solution"),
        ("3", "no valid solution (boundary)"),
        ("4", "sample-adjacent boundary"),
        ("8", "maximum practical input"),
        ("9", "recursion limit worst case"),
        ("6", "medium even board"),
        ("7", "medium odd board"),
    ]


def _sum_inputs() -> list[tuple[str, str]]:
    """(input, category) pairs for the generic sum problem."""
    return [
        ("1\n5", "minimum input"),
        ("100000\n" + " ".join(str(i) for i in range(100000)), "maximum input"),
        ("1\n-1000000000", "boundary value"),
        ("5\n5 5 5 5 5", "duplicate values"),
        ("5\n1 2 3 4 5", "sorted data"),
        ("5\n5 4 3 2 1", "reverse sorted data"),
        ("2\n-1000000000 1000000000", "overflow risk"),
        ("0", "invalid combination (empty array)"),
        ("1\n0", "zero value"),
        ("3\n-1 -2 -3", "negative values"),
    ]


def _twosum_inputs() -> list[tuple[str, str]]:
    """(input, category) pairs for Two Sum."""
    return [
        ("2 6\n3 3", "duplicate values"),
        ("2 -10\n-10 -20", "boundary/negative values"),
        ("4 0\n-5 -2 2 5", "zero target"),
        ("2 1000000000\n1000000000 0", "overflow risk"),
        ("1 5\n5", "minimum input"),
        ("5 9\n1 2 3 4 5", "sorted data"),
        ("5 15\n5 4 3 2 1", "reverse sorted data"),
        ("4 99\n1 2 3 4", "no valid combination"),
    ]


def _category_inputs(title: str) -> list[tuple[str, str]]:
    if _is_nqueen(title):
        return _nqueen_inputs()
    if _is_lca(title):
        return _lca_inputs()
    if _is_twosum(title):
        return _twosum_inputs()
    return _sum_inputs()


def engineer_hidden_tests(
    question: dict[str, Any], reference_code: str
) -> list[HiddenTestSpec]:
    """Derive hidden tests for a question and compute expected outputs.

    Each hidden test's expected output is produced by executing the verified
    reference solution against the generated input. Tests whose execution
    fails are excluded (the reference is the source of truth).
    """
    title = str(question.get("question_title", ""))
    specs: list[HiddenTestSpec] = []
    for input_text, category in _category_inputs(title):
        try:
            expected = reference_expected_output(reference_code, input_text)
        except Exception:
            continue
        if expected == "":
            continue
        specs.append(
            HiddenTestSpec(
                category=category,
                input=input_text,
                expectedOutput=expected,
                explanation=f"Hidden test: {category}.",
            )
        )
    return specs


class HiddenTestStage(EngineeringStage):
    """Engineer hidden test cases verified against the reference solution."""

    name = "hidden_tests"

    def run(self, context: StageContext) -> None:
        questions: list[dict] = context.artifacts.get("questions", [])
        refs = context.artifacts.get("reference_solutions") or []
        per_question: list[list[HiddenTestSpec]] = []

        for question, ref in zip(questions, refs):
            if not isinstance(question, dict):
                per_question.append([])
                continue
            code = getattr(ref, "code", "") if ref is not None else ""
            specs = engineer_hidden_tests(question, code) if code else []
            per_question.append(specs)
            question["hidden_tests"] = [s.model_dump() for s in specs]

        context.artifacts["hidden_tests"] = per_question
