"""Sample & hidden test engineering.

Owns exactly one artifact: the complete set of sample and hidden test cases
with weight allocation. Hidden tests are only engineered after the reference
solution has been verified (enforced by the pipeline gate), and every generated
test is re-verified against the reference solution before the stage returns.
"""

from __future__ import annotations

from typing import Any

from src.engineering.execution import reference_expected_output
from src.engineering.stages.base import EngineeringStage, StageContext
from src.engineering.stages.reference import verify_reference


def _is_nqueen(title: str) -> bool:
    clean = title.lower()
    return any(k in clean for k in ["n_queen", "n-queen", "n queen", "51"])


def _is_twosum(title: str) -> bool:
    clean = title.lower()
    return any(k in clean for k in ["two sum", "leetcode 1"])


def _is_lca(title: str) -> bool:
    clean = title.lower()
    return any(k in clean for k in ["lowest common ancestor", "lca", "236"])


def build_test_cases(
    title: str,
    topic: str,
    examples: list[dict[str, Any]],
    reference_code: str = "",
    test_inputs: list[tuple[str, str]] | None = None,
) -> list[dict[str, Any]]:
    """Generate a complete set of sample and hidden test cases with 100% weight."""
    if _is_nqueen(title):
        return [
            {
                "input": "4",
                "expected_output": "Total Solutions: 2",
                "explanation": "Sample case for 4-queens.",
                "is_sample": True,
                "order_index": 0,
                "weight": 25,
            },
            {
                "input": "1",
                "expected_output": "Total Solutions: 1",
                "explanation": "Sample case for 1-queen.",
                "is_sample": True,
                "order_index": 1,
                "weight": 25,
            },
            {
                "input": "8",
                "expected_output": "Total Solutions: 92",
                "explanation": "Hidden case for 8-queens.",
                "is_sample": False,
                "order_index": 2,
                "weight": 25,
            },
            {
                "input": "2",
                "expected_output": "Total Solutions: 0",
                "explanation": "Hidden boundary case for 2-queens.",
                "is_sample": False,
                "order_index": 3,
                "weight": 15,
            },
            {
                "input": "5",
                "expected_output": "Total Solutions: 10",
                "explanation": "Hidden case for 5-queens.",
                "is_sample": False,
                "order_index": 4,
                "weight": 10,
            },
        ]

    if _is_lca(title):
        return [
            {
                "input": "11 5 1\n3 5 1 6 2 0 8 0 0 7 4",
                "expected_output": "3",
                "explanation": "Sample: LCA of 5 and 1 is 3.",
                "is_sample": True,
                "order_index": 0,
                "weight": 25,
            },
            {
                "input": "11 5 4\n3 5 1 6 2 0 8 0 0 7 4",
                "expected_output": "5",
                "explanation": "Sample: node is a descendant of itself.",
                "is_sample": True,
                "order_index": 1,
                "weight": 25,
            },
            {
                "input": "2 1 2\n1 2",
                "expected_output": "1",
                "explanation": "Hidden: two-node tree.",
                "is_sample": False,
                "order_index": 2,
                "weight": 20,
            },
            {
                "input": "3 2 3\n1 2 3",
                "expected_output": "1",
                "explanation": "Hidden: LCA is the root.",
                "is_sample": False,
                "order_index": 3,
                "weight": 15,
            },
            {
                "input": "5 6 2\n3 5 1 6 2",
                "expected_output": "5",
                "explanation": "Hidden: one node is an ancestor of the other.",
                "is_sample": False,
                "order_index": 4,
                "weight": 15,
            },
        ]

    if _is_twosum(title):
        return [
            {
                "input": "2 6\n3 3",
                "expected_output": "0 1",
                "explanation": "Sample: duplicate values form the pair.",
                "is_sample": True,
                "order_index": 0,
                "weight": 25,
            },
            {
                "input": "4 9\n2 7 11 15",
                "expected_output": "0 1",
                "explanation": "Sample: classic two-sum.",
                "is_sample": True,
                "order_index": 1,
                "weight": 25,
            },
            {
                "input": "5 9\n1 2 3 4 5",
                "expected_output": "3 4",
                "explanation": "Hidden: pair near the end of the array.",
                "is_sample": False,
                "order_index": 2,
                "weight": 20,
            },
            {
                "input": "4 0\n-5 -2 2 5",
                "expected_output": "1 2",
                "explanation": "Hidden: zero target with negatives.",
                "is_sample": False,
                "order_index": 3,
                "weight": 15,
            },
            {
                "input": "2 1000000000\n1000000000 0",
                "expected_output": "0 1",
                "explanation": "Hidden: large boundary values.",
                "is_sample": False,
                "order_index": 4,
                "weight": 15,
            },
        ]

    cases: list[dict[str, Any]] = []
    idx = 0
    if examples:
        for ex in examples:
            cases.append(
                {
                    "input": str(ex.get("input", "1 2 3")),
                    "expected_output": str(ex.get("output", "") or ex.get("expected_output", "6")),
                    "explanation": str(ex.get("explanation", "Sample example case.")),
                    "is_sample": True,
                    "order_index": idx,
                    "weight": 15,
                }
            )
            idx += 1

    hidden = _contract_hidden_cases(test_inputs, reference_code)
    if hidden is None:
        hidden = [
            {
                "input": "0",
                "expected_output": "0",
                "explanation": "Boundary test case with zero input.",
            },
            {
                "input": "100000",
                "expected_output": "100000",
                "explanation": "Large scale boundary performance case.",
            },
            {
                "input": "-1 -2 -3",
                "expected_output": "-6",
                "explanation": "Negative edge test case.",
            },
        ]

    if not cases:
        cases.append(
            {
                "input": "5\n1 2 3 4 5",
                "expected_output": "15",
                "explanation": "Sample test case.",
                "is_sample": True,
                "order_index": 0,
                "weight": 20,
            }
        )
        idx = 1

    current_weight = sum(c["weight"] for c in cases)
    rem_weight = max(100 - current_weight, 30)
    weight_per_hidden = max(rem_weight // len(hidden), 10)

    for hc in hidden:
        cases.append(
            {
                "input": hc["input"],
                "expected_output": hc["expected_output"],
                "explanation": hc["explanation"],
                "is_sample": False,
                "order_index": idx,
                "weight": weight_per_hidden,
            }
        )
        idx += 1

    return cases


def _contract_hidden_cases(
    test_inputs: list[tuple[str, str]] | None,
    reference_code: str,
) -> list[dict[str, Any]] | None:
    """Build problem-contract hidden tests from curated ``test_inputs``.

    Each hidden test's expected output is produced by executing the verified
    reference solution against the curated input — so every shipped hidden
    case matches the problem's real I/O contract and passes re-verification.
    Returns ``None`` when the problem carries no curated inputs (callers then
    fall back to the generic archetype hidden set).
    """
    if not test_inputs or not reference_code.strip():
        return None
    hidden: list[dict[str, Any]] = []
    for input_text, description in test_inputs:
        if not str(input_text).strip():
            continue
        try:
            expected = reference_expected_output(reference_code, str(input_text))
        except Exception:
            continue
        if expectation_is_blank(expected):
            continue
        hidden.append(
            {
                "input": str(input_text),
                "expected_output": expected,
                "explanation": f"Hidden: {description}.",
            }
        )
    return hidden or None


def expectation_is_blank(output: str | None) -> bool:
    return output is None or str(output).strip() == ""


class TestCaseStage(EngineeringStage):
    """Produce sample + hidden test cases for every question."""

    name = "test_cases"

    def run(self, context: StageContext) -> None:
        questions: list[dict] = context.artifacts.get("questions", [])
        refs = context.artifacts.get("reference_solutions") or []
        profiles = context.artifacts.get("problem_profiles") or []
        topics = context.variables.get("topics", []) or ["Algorithms"]
        for q_index, question in enumerate(questions):
            if not isinstance(question, dict):
                continue
            q_test_cases = question.get("test_cases") or []
            if not q_test_cases or not any(not tc.get("is_sample") for tc in q_test_cases):
                title = str(question.get("question_title", ""))
                examples = question.get("examples") or q_test_cases
                topic = topics[0] if topics else "Algo"
                ref = refs[q_index] if q_index < len(refs) else None
                reference_code = getattr(ref, "code", "") if ref is not None else ""
                profile = profiles[q_index] if q_index < len(profiles) else None
                test_inputs = profile.get("test_inputs") if isinstance(profile, dict) else None
                question["test_cases"] = build_test_cases(
                    title, topic, examples, reference_code=reference_code, test_inputs=test_inputs
                )
        context.artifacts["test_cases"] = [
            q.get("test_cases", []) for q in questions if isinstance(q, dict)
        ]
        self._verify_against_reference(context)

    def _verify_against_reference(self, context: StageContext) -> None:
        """Re-verify generated tests against the reference solutions."""
        refs = context.artifacts.get("reference_solutions") or []
        questions: list[dict] = context.artifacts.get("questions", [])
        for ref, question in zip(refs, questions):
            if not isinstance(question, dict):
                continue
            test_cases = question.get("test_cases") or []
            if not test_cases:
                continue
            code = getattr(ref, "code", "")
            if code:
                ref.verified = verify_reference(code, test_cases)
        context.artifacts["reference_verified"] = all(r.verified for r in refs) if refs else True
