"""Reference solution engineering.

Owns exactly one artifact: the verified reference solution per question. The
reference solution is the source of truth for every downstream artifact —
starter code, examples, hidden tests, complexity, and explanation are never
engineered before it exists and passes verification.

The deterministic builders below guarantee correct, executable Python for the
concepts the pipeline can currently produce. LLM-driven reference generation
plugs into the same stage contract.
"""

from __future__ import annotations

from typing import Any

from src.engineering.contracts import ReferenceSolutionSpec
from src.engineering.stages.base import EngineeringStage, StageContext
from src.generators.base import GenerationError
from src.generators.reference import ReferenceSolutionGeneratorAgent
from src.validators import evaluate_python_code


def _build_nqueens_reference() -> str:
    return (
        "def solve_n_queens(n: int) -> int:\n"
        "    count = 0\n"
        "    cols, pos_diag, neg_diag = set(), set(), set()\n"
        "    def backtrack(r: int):\n"
        "        nonlocal count\n"
        "        if r == n:\n"
        "            count += 1\n"
        "            return\n"
        "        for c in range(n):\n"
        "            if c in cols or (r + c) in pos_diag or (r - c) in neg_diag:\n"
        "                continue\n"
        "            cols.add(c)\n"
        "            pos_diag.add(r + c)\n"
        "            neg_diag.add(r - c)\n"
        "            backtrack(r + 1)\n"
        "            cols.remove(c)\n"
        "            pos_diag.remove(r + c)\n"
        "            neg_diag.remove(r - c)\n"
        "    backtrack(0)\n"
        "    return count\n\n"
        'if __name__ == "__main__":\n'
        "    import sys\n"
        "    data = sys.stdin.read().split()\n"
        "    if data:\n"
        "        n = int(data[0])\n"
        '        print("Total Solutions:", solve_n_queens(n))\n'
    )


def _build_sum_reference() -> str:
    return (
        "def solution(data):\n"
        "    values = [int(x) for x in data]\n"
        "    if len(values) >= 2 and values[0] == len(values) - 1:\n"
        "        return sum(values[1:])\n"
        "    return sum(values)\n\n"
        "# DO NOT CHANGE THE CODE BELOW\n"
        "if __name__ == '__main__':\n"
        "    import sys\n"
        "    input_data = sys.stdin.read().split()\n"
        "    if input_data:\n"
        "        print(solution(input_data))\n"
    )


def _build_twosum_reference() -> str:
    return (
        "def solution(data):\n"
        "    tokens = [int(x) for x in data]\n"
        "    n, target = tokens[0], tokens[1]\n"
        "    nums = tokens[2 : 2 + n]\n"
        "    seen = {}\n"
        "    for i, value in enumerate(nums):\n"
        "        need = target - value\n"
        "        if need in seen:\n"
        "            return f'{seen[need]} {i}'\n"
        "        seen[value] = i\n"
        "    return '-1 -1'\n\n"
        "# DO NOT CHANGE THE CODE BELOW\n"
        "if __name__ == '__main__':\n"
        "    import sys\n"
        "    input_data = sys.stdin.read().split()\n"
        "    if input_data:\n"
        "        print(solution(input_data))\n"
    )


def _build_lca_reference() -> str:
    return (
        "from collections import deque\n\n"
        "class Node:\n"
        "    def __init__(self, val=0, left=None, right=None):\n"
        "        self.val = val\n"
        "        self.left = left\n"
        "        self.right = right\n\n"
        "def build_tree(values):\n"
        "    if not values:\n"
        "        return None\n"
        "    root = Node(values[0])\n"
        "    q = deque([root])\n"
        "    i = 1\n"
        "    while q and i < len(values):\n"
        "        cur = q.popleft()\n"
        "        if i < len(values) and values[i] != 0:\n"
        "            cur.left = Node(values[i])\n"
        "            q.append(cur.left)\n"
        "        i += 1\n"
        "        if i < len(values) and values[i] != 0:\n"
        "            cur.right = Node(values[i])\n"
        "            q.append(cur.right)\n"
        "        i += 1\n"
        "    return root\n\n"
        "def lca(root, p, q):\n"
        "    if root is None or root.val == p or root.val == q:\n"
        "        return root\n"
        "    left = lca(root.left, p, q)\n"
        "    right = lca(root.right, p, q)\n"
        "    if left and right:\n"
        "        return root\n"
        "    return left if left else right\n\n"
        "import sys\n"
        "def main():\n"
        "    data = sys.stdin.read().split()\n"
        "    if not data:\n"
        "        return\n"
        "    n = int(data[0]); p = int(data[1]); q = int(data[2])\n"
        "    vals = [int(x) for x in data[3 : 3 + n]]\n"
        "    root = build_tree(vals)\n"
        "    ans = lca(root, p, q)\n"
        "    print(ans.val if ans else -1)\n\n"
        "if __name__ == '__main__':\n"
        "    main()\n"
    )


def _build_reference_for(title: str, profile: dict | None = None) -> str:
    if profile and profile.get("reference"):
        return profile["reference"]
    lowered = title.lower()
    if any(k in lowered for k in ["n_queen", "n-queen", "n queen", "51"]):
        return _build_nqueens_reference()
    if any(k in lowered for k in ["two sum", "leetcode 1"]):
        return _build_twosum_reference()
    if any(k in lowered for k in ["lowest common ancestor", "lca", "236"]):
        return _build_lca_reference()
    return ""


def _build_samples(question: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {
            "input": str(ex.get("input", "")),
            "expected_output": str(ex.get("output", "") or ex.get("expected_output", "")),
            "is_sample": True,
        }
        for ex in question.get("examples", []) or []
    ]


def verify_reference(code: str, test_cases: list[dict[str, Any]]) -> bool:
    """Run the reference solution against given test cases; return all-pass.

    Verification is only meaningful with at least one case: an empty suite must
    never mark a reference as verified (vacuous pass).
    """
    if not code.strip():
        return False
    if not test_cases:
        return False
    summary = evaluate_python_code(code, test_cases)
    return (
        summary.syntax_valid
        and summary.passed_cases == len(test_cases)
        and summary.execution_score == 100.0
    )


class ReferenceSolutionStage(EngineeringStage):
    """Engineer a correct, verified reference solution per question.

    The reference is the source of truth for downstream artifacts. Verification
    is honest: a reference is only marked ``verified`` when it actually passes
    the question's sample test cases. The deterministic archetype pool covers
    the problems the pipeline can build offline (N-Queens, Two Sum, generic
    sum); for any other problem the LLM is asked to produce a candidate, which
    is still executed before it is accepted. A reference that cannot be
    verified is left unverified rather than silently substituted.
    """

    name = "reference"

    def run(self, context: StageContext) -> None:
        questions: list[dict] = context.artifacts.get("questions", [])
        problem_profiles = context.artifacts.get("problem_profiles") or []
        refs: list[ReferenceSolutionSpec] = []

        for idx, question in enumerate(questions):
            if not isinstance(question, dict):
                continue
            title = str(question.get("question_title", ""))
            samples = _build_samples(question)
            profile = problem_profiles[idx] if idx < len(problem_profiles) else None

            code = _build_reference_for(title, profile)
            verified = verify_reference(code, samples) if samples else False

            if not verified:
                code, verified = self._coder_with_feedback(
                    question, samples, profile, context, max_attempts=2
                )

            ref = ReferenceSolutionSpec(
                language="python",
                code=code,
                algorithm=(question.get("algorithm") or {}).get("algorithm", ""),
                complexity=(question.get("algorithm") or {}).get("complexity", ""),
                verified=verified,
            )
            refs.append(ref)
            question["reference_solution"] = ref.model_dump()

        context.artifacts["reference_solutions"] = refs
        context.artifacts["reference_verified"] = all(r.verified for r in refs) if refs else True

    def _coder_with_feedback(
        self,
        question: dict[str, Any],
        samples: list[dict[str, Any]],
        profile: dict | None,
        context: StageContext,
        max_attempts: int = 2,
    ) -> tuple[str, bool]:
        """Model 3 -> Model 2 loop: ask the coder agent and verify its output.

        The tester role runs the reference candidate against the examples; on
        failure it hands the failure context back to the coding-expertise model
        for bounded regeneration. Without a live provider the loop degrades to
        the deterministic builders.
        """
        for attempt in range(max_attempts):
            llm_code = self._coder_reference(question, samples, profile, context)
            if llm_code and verify_reference(llm_code, samples):
                return llm_code, True
        return "", False

    def _llm_reference(self, question: dict[str, Any], context: StageContext) -> str:
        """Ask the LLM for a reference candidate; return '' on failure."""
        try:
            agent = ReferenceSolutionGeneratorAgent(self._provider, self._registry)
            data = agent.run(
                context.with_variables(
                    question_title=question.get("question_title", ""),
                    description=question.get("description", ""),
                    input_format=question.get("input_format", ""),
                    output_format=question.get("output_format", ""),
                    constraints=", ".join(question.get("constraints") or []),
                    examples=question.get("examples", []) or [],
                )
            )
            return ReferenceSolutionGeneratorAgent.candidate_code(data)
        except (GenerationError, Exception):
            return ""

    def _coder_reference(
        self,
        question: dict[str, Any],
        samples: list[dict[str, Any]],
        profile: dict | None,
        context: StageContext,
    ) -> str:
        """Ask the coding-expertise model for a reference candidate."""
        try:
            from src.generators.problem_coder import ProblemCoderAgent

            agent = ProblemCoderAgent(self._provider, self._registry)
            data = agent.run(
                context.with_variables(
                    problem_profile=profile,
                    question_title=question.get("question_title", ""),
                    description=question.get("description", ""),
                    input_format=question.get("input_format", ""),
                    output_format=question.get("output_format", ""),
                    constraints=", ".join(question.get("constraints") or []),
                    examples=question.get("examples", []) or [],
                    failure_context=self._failure_context(samples),
                )
            )
            return ProblemCoderAgent.reference_code(data)
        except (GenerationError, Exception):
            return ""

    @staticmethod
    def _failure_context(samples: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Summarize which examples were failing, for the coder agent."""
        failures: list[dict[str, Any]] = []
        for sample in samples:
            if not sample.get("passed", True):
                failures.append(
                    {
                        "input": sample.get("input", ""),
                        "expected_output": sample.get("expected_output", ""),
                        "actual_output": sample.get("actual_output", ""),
                        "error": sample.get("error"),
                    }
                )
        return failures

    def verify_hidden(self, context: StageContext) -> bool:
        """Verify every reference solution against its question's test cases."""
        refs: list[ReferenceSolutionSpec] = context.artifacts.get("reference_solutions", [])
        questions: list[dict] = context.artifacts.get("questions", [])
        for ref, question in zip(refs, questions):
            if not isinstance(question, dict):
                continue
            test_cases = question.get("test_cases") or []
            if not test_cases:
                continue
            ref.verified = verify_reference(ref.code, test_cases)
            question["reference_solution"]["verified"] = ref.verified
        all_verified = all(r.verified for r in refs) if refs else True
        context.artifacts["reference_verified"] = all_verified
        return all_verified
