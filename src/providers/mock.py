"""Mock LLM provider for local development and deterministic tests."""

from __future__ import annotations

import json
import time

from src.core.base import TokenUsage
from src.core.constants import ProviderName
from src.providers.base import AIProvider, LLMRequest, LLMResponse


def _parse_assignments(text: str) -> list[tuple[str, str]]:
    """Parse explicit per-question specs like "1 Easy on Hash Tables, 1 Hard on DP".

    Returns a list of (topic, difficulty) tuples in order. Topic matching stops at
    the next assignment or a trailing comma/period, so multi-word topics survive.
    """
    import re

    matches = re.findall(
        r"(\d+)\s+(easy|medium|hard)\b.{0,40}?\bon\b\s+([A-Za-z][A-Za-z &+#-]*)",
        text,
        re.IGNORECASE,
    )
    result: list[tuple[str, str]] = []
    for _, diff, raw_topic in matches:
        topic = raw_topic.strip().rstrip(".,;")
        topic = re.split(r"\s+\d+\s+(?:easy|medium|hard)\b", topic)[0].strip()
        result.append((topic, diff.upper()))
    return result


class MockProvider(AIProvider):
    """Deterministic provider used when no real API credentials exist.

    Dispatches on prompt hints in the request (intent, planner, question,
    reference solution, metadata, …) and returns valid structured JSON per
    agent contract so downstream components receive realistic content without
    network I/O. Unmatched requests fall through to a generic JSON echo of the
    last user message.
    """

    name = ProviderName.MOCK

    def __init__(self, seed: str = "mock") -> None:
        self._seed = seed

    def generate(self, request: LLMRequest) -> LLMResponse:
        start = time.perf_counter()
        content = self._render(request)
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        total = sum(len(m.content) for m in request.messages)
        return LLMResponse(
            content=content,
            provider=self.name,
            model=request.model,
            usage=TokenUsage(
                input_tokens=total,
                output_tokens=len(content),
                total_tokens=total + len(content),
            ),
            latency_ms=elapsed_ms,
            finish_reason="stop",
        )

    def _render(self, request: LLMRequest) -> str:
        all_text = " ".join(m.content for m in request.messages).lower()
        user_msgs = [m.content for m in request.messages if m.role == "user"]
        user_text = " ".join(user_msgs).lower()

        # 0a. Problem Researcher Agent (PROBLEM_RESEARCHER): the websearch role.
        if "problem_researcher" in all_text or "websearch" in all_text:
            profile = self._research_profile(user_text)
            return json.dumps(profile, ensure_ascii=False)

        # 0b. Problem Coder Agent (PROBLEM_CODER): the coding-expertise role.
        if "problem_coder" in all_text or "coding-expertise" in all_text:
            return json.dumps(self._coder_response(user_text), ensure_ascii=False)

        # 0. Reference Solution Generator Agent (REFERENCE_SOLUTION_GENERATOR).
        # Checked first: this prompt is saturated with words matched by the
        # intent/question branches below.
        if "reference_solution_generator" in all_text or "reference solution" in all_text:
            if any(k in user_text for k in ["n queen", "n-queen", "nqueen", "51", "n_queen"]):
                code = (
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
                algorithm = "Backtracking"
                complexity = "O(N!) worst case"
            elif "two sum" in user_text or "leetcode 1" in user_text:
                code = (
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
                    'if __name__ == "__main__":\n'
                    "    import sys\n"
                    "    input_data = sys.stdin.read().split()\n"
                    "    if input_data:\n"
                    "        print(solution(input_data))\n"
                )
                algorithm = "Hash table lookup"
                complexity = "O(N)"
            else:
                code = (
                    "def solution(data):\n"
                    "    values = [int(x) for x in data]\n"
                    "    if len(values) >= 2 and values[0] == len(values) - 1:\n"
                    "        return sum(values[1:])\n"
                    "    return sum(values)\n\n"
                    'if __name__ == "__main__":\n'
                    "    import sys\n"
                    "    input_data = sys.stdin.read().split()\n"
                    "    if input_data:\n"
                    "        print(solution(input_data))\n"
                )
                algorithm = "Summation"
                complexity = "O(N)"
            return json.dumps(
                {
                    "language": "python",
                    "code": code,
                    "algorithm": algorithm,
                    "complexity": complexity,
                },
                ensure_ascii=False,
            )

        # 1. Intent Analyzer Agent (PROMPT-001)
        if "prompt-001" in all_text:
            is_nqueen = any(k in all_text for k in ["n queen", "n-queen", "nqueen", "51", "n_queen"])
            title = "N-Queens Assessment (LeetCode 51)" if is_nqueen else "Coding Assessment"
            topics = ["Backtracking", "Recursion"] if is_nqueen else ["Data Structures", "Algorithms"]
            diff = "HARD" if is_nqueen else "MEDIUM"
            import re
            qc_m = re.search(r"(\d+)\s*[-_\s]*(?:question|item|problem|task)", user_text)
            q_count = int(qc_m.group(1)) if qc_m else (1 if is_nqueen else 2)
            return json.dumps(
                {
                    "purpose": "",
                    "assessmentTitle": title,
                    "assessmentType": "Coding",
                    "audience": "Software Developers",
                    "difficulty": diff,
                    "languages": ["python", "java", "cpp"],
                    "topics": topics,
                    "learningObjectives": ["Problem Solving", "Algorithmic Efficiency"],
                    "questionCount": q_count,
                    "durationMinutes": 60,
                    "passingScore": 70,
                    "constraints": {},
                    "tags": ["coding", "assessment"],
                },
                ensure_ascii=False,
            )

        # 2. Assessment Planner Agent (PROMPT-004). Dispatched on its exact prompt
        # ID: the QUESTION_GENERATOR prompt (PROMPT-008) also contains the word
        # "blueprint", so a loose keyword match here would hijack question requests.
        if "prompt-004" in all_text:
            is_nqueen = any(k in user_text for k in ["n queen", "n-queen", "nqueen", "51", "n_queen"])
            topic = "Backtracking" if is_nqueen else "Algorithms"
            import re
            qc_m = re.search(r"(\d+)\s*[-_\s]*(?:question|item|problem|task)", user_text)
            q_count = int(qc_m.group(1)) if qc_m else (1 if is_nqueen else 2)
            assignments = _parse_assignments(user_text)
            if assignments:
                q_count = len(assignments)
                q_plan = [
                    {
                        "questionId": f"Q{idx+1}",
                        "purpose": f"Evaluate {asg_topic} at {asg_diff} difficulty",
                        "difficulty": asg_diff,
                        "primaryTopic": asg_topic,
                        "marks": round(100.0 / q_count, 2),
                    }
                    for idx, (asg_topic, asg_diff) in enumerate(assignments)
                ]
            else:
                q_plan = [
                    {
                        "questionId": f"Q{idx+1}",
                        "purpose": f"Evaluate problem solving {idx+1}",
                        "difficulty": "HARD" if is_nqueen else "MEDIUM",
                        "primaryTopic": topic,
                        "marks": round(100.0 / q_count, 2),
                    }
                    for idx in range(q_count)
                ]
            return json.dumps(
                {
                    "assessment": {"title": "Assessment Blueprint"},
                    "sections": [],
                    "questionPlan": q_plan,
                },
                ensure_ascii=False,
            )

        # 3. Question Generator Agent (PROMPT-008)
        if "prompt-008" in all_text or "question" in all_text or "problemstatement" in all_text:
            if any(k in user_text for k in ["n queen", "n-queen", "nqueen", "51", "n_queen"]):
                return json.dumps(
                    {
                        "questionTitle": "N-Queens Problem (LeetCode 51)",
                        "difficulty": "HARD",
                        "marks": 50.0,
                        "tags": ["backtracking", "recursion", "n_queens", "chess"],
                        "description": (
                            "The n-queens puzzle is the problem of placing n queens on an n x n chessboard "
                            "such that no two queens attack each other.\n\n"
                            "Given an integer N, return the total number of distinct solutions to the n-queens puzzle.\n\n"
                            "Implement `solve_n_queens(n)`. A fixed driver harness reads N from stdin and prints `Total Solutions: <value>`."
                        ),
                        "problemStatement": "Given an integer N, compute the total number of distinct placements of N queens on an N x N chessboard where no two queens attack each other.",
                        "inputFormat": "A single line containing an integer N.",
                        "outputFormat": "A single line: Total Solutions: <value>",
                        "constraints": ["1 <= N <= 9", "Time Limit: 2.0 seconds"],
                        "examples": [
                            {
                                "input": "4",
                                "output": "Total Solutions: 2",
                                "explanation": "There are 2 distinct board configurations for 4 queens.",
                            },
                            {
                                "input": "1",
                                "output": "Total Solutions: 1",
                                "explanation": "For N=1, there is 1 trivial solution.",
                            },
                        ],
                        "explanation": "Use backtracking to place queens row by row while tracking attacked columns and diagonals.",
                        "expectedFunctionSignature": "def solve_n_queens(n: int) -> int",
                    },
                    ensure_ascii=False,
                )

            if "two sum" in user_text or "leetcode 1" in user_text:
                return json.dumps(
                    {
                        "questionTitle": "Two Sum (LeetCode 1)",
                        "difficulty": "EASY",
                        "marks": 50.0,
                        "tags": ["array", "hash_table"],
                        "description": "Given an array of integers nums and an integer target, return indices of the two numbers such that they add up to target.",
                        "problemStatement": "Find two indices in nums that sum to target.",
                        "inputFormat": "First line contains N and Target. Next line contains N integers.",
                        "outputFormat": "Two space-separated indices.",
                        "constraints": ["2 <= N <= 10^4", "-10^9 <= nums[i] <= 10^9"],
                        "examples": [
                            {"input": "4 9\n2 7 11 15", "output": "0 1", "explanation": "nums[0] + nums[1] == 9"}
                        ],
                    },
                    ensure_ascii=False,
                )

            # Generic valid QuestionSpec for mock provider
            return json.dumps(
                {
                    "questionTitle": "Algorithmic Problem",
                    "difficulty": "Medium",
                    "marks": 50.0,
                    "tags": ["algorithm", "data_structures"],
                    "description": "Implement an efficient solution to process the input array and calculate the expected result.",
                    "problemStatement": "Given N elements, compute the optimal output according to the problem rules.",
                    "inputFormat": "First line contains N. Next line contains N space-separated integers.",
                    "outputFormat": "Print the calculated integer result.",
                    "constraints": ["1 <= N <= 10^5", "Time Limit: 2.0 seconds"],
                    "examples": [
                        {"input": "5\n1 2 3 4 5", "output": "15", "explanation": "Sum of elements is 15."}
                    ],
                    "explanation": "Iterate through the array and aggregate the total.",
                },
                ensure_ascii=False,
            )

        # 4. Metadata Generator
        if "metadata" in all_text:
            return json.dumps(
                {
                    "assessmentName": "Coding Assessment",
                    "description": "Comprehensive algorithmic assessment.",
                    "durationMinutes": 60,
                    "passingScore": 70,
                    "sebEnabled": False,
                },
                ensure_ascii=False,
            )

        # Default fallback JSON
        return json.dumps(
            {
                "status": "ok",
                "provider": "mock",
                "seed": self._seed,
            },
            ensure_ascii=False,
        )

    def _research_profile(self, text: str) -> dict:
        """Return the curated problem profile for a researcher request."""
        from src.engineering.problems import lookup_problem

        profile = lookup_problem(text)
        if profile is None:
            return {
                "id": "",
                "slug": "",
                "title": "Coding Problem",
                "topics": ["Algorithms"],
                "difficulty": "MEDIUM",
                "description": "Generic algorithmic assessment.",
                "input_format": "Standard input.",
                "output_format": "Standard output.",
                "constraints": ["1 <= N <= 10^5"],
                "examples": [],
                "algorithm": "Linear scan",
                "complexity": "O(N)",
            }
        return profile
    def _coder_response(self, text: str) -> dict:
        """Return a reference-code answer for a coder request."""
        from src.engineering.problems import lookup_problem
        from src.engineering.stages.reference import _build_lca_reference

        profile = lookup_problem(text)
        if profile is None:
            from src.engineering.stages.reference import _build_sum_reference

            return {
                "question_title": "Coding Problem",
                "reference_code": _build_sum_reference(),
                "algorithm": "Summation",
                "complexity": "O(N)",
            }
        return {
            "question_title": profile["title"],
            "description": profile["description"],
            "input_format": profile["input_format"],
            "output_format": profile["output_format"],
            "constraints": profile["constraints"],
            "examples": profile["examples"],
            "reference_code": profile.get("reference") or _build_lca_reference(),
            "algorithm": profile["algorithm"],
            "complexity": profile["complexity"],
        }

    def health(self) -> dict:
        return {"provider": self.name.value, "healthy": True, "mode": "mock"}
