"""Stress test engineering.

Produces a per-question ``StressTestReport`` by running the verified reference
solution against many randomized inputs and confirming the reference is
self-consistent (every run completes within the timeout). A stress report is
only produced after the reference solution has been verified.
"""

from __future__ import annotations

import random
from typing import Any

from src.engineering.contracts import StressTestReport
from src.engineering.execution import run_code_output
from src.engineering.stages.base import EngineeringStage, StageContext

_DEFAULT_ROUNDS = 25
_MAX_INPUT_SIZE = 500


def _is_nqueen(title: str) -> bool:
    clean = title.lower()
    return any(k in clean for k in ["n_queen", "n-queen", "n queen", "51"])


def _is_twosum(title: str) -> bool:
    clean = title.lower()
    return any(k in clean for k in ["two sum", "leetcode 1"])


def _is_lca(title: str) -> bool:
    clean = title.lower()
    return any(k in clean for k in ["lowest common ancestor", "lca", "236"])


def _random_input(question: dict[str, Any] | None, rng: random.Random) -> str:
    """Generate a random input that respects the problem's I/O contract.

    The stress tester must feed the reference inputs in the same shape the
    platform will use; a mismatched input format either times out the
    reference (N-Queens with a huge board) or tests nothing meaningful.
    """
    title = str((question or {}).get("question_title", ""))
    if _is_nqueen(title):
        # N-Queens is O(N!) and bounded to 1 <= N <= 9; keep the board small.
        return str(rng.randint(1, 9))
    if _is_twosum(title):
        n = rng.randint(2, _MAX_INPUT_SIZE)
        target = rng.randint(-(10**6), 10**6)
        values = [rng.randint(-(10**6), 10**6) for _ in range(n)]
        return f"{n} {target}\n{' '.join(str(v) for v in values)}"
    if _is_lca(title):
        n = rng.randint(2, 64)
        values = [rng.randint(-100, 100) for _ in range(n)]
        # Guarantee P and Q exist in the level-order serialization so the
        # reference always resolves a node rather than exercising the -1 path.
        p = values[1]
        q = values[2] if n > 2 else values[0]
        return f"{n} {p} {q}\n{' '.join(str(v) for v in values)}"
    n = rng.randint(1, _MAX_INPUT_SIZE)
    values = [rng.randint(-(10**6), 10**6) for _ in range(n)]
    return f"{n}\n{' '.join(str(v) for v in values)}"


def stress_test_reference(
    reference_code: str,
    rounds: int = _DEFAULT_ROUNDS,
    seed: int = 42,
    timeout_seconds: float = 3.0,
    question: dict[str, Any] | None = None,
) -> StressTestReport:
    """Run the reference solution on many randomized inputs.

    Because the reference is the source of truth, the stress test confirms it
    executes cleanly (no crashes, no timeouts) across the input space. Each
    run must produce a non-empty output. Inputs are shaped to the problem's
    contract via ``question`` when provided.
    """
    rng = random.Random(seed)
    passed = 0
    failed = 0
    notes: list[str] = []
    max_input_size = 0

    for _ in range(rounds):
        input_text = _random_input(question, rng)
        size = len(input_text)
        max_input_size = max(max_input_size, size)
        try:
            output = run_code_output(reference_code, input_text, timeout_seconds=timeout_seconds)
            if output != "":
                passed += 1
            else:
                failed += 1
                notes.append(f"Round produced empty output for input size {size}.")
        except Exception as exc:
            failed += 1
            notes.append(f"Round failed (input size {size}): {exc}")

    return StressTestReport(
        rounds=rounds,
        passed=passed,
        failed=failed,
        maxInputSize=max_input_size,
        notes=notes,
        passed_all=failed == 0,
    )


class StressTestStage(EngineeringStage):
    """Produce a stress-test report per question against the reference."""

    name = "stress_tests"

    def run(self, context: StageContext) -> None:
        refs = context.artifacts.get("reference_solutions") or []
        questions: list[dict] = context.artifacts.get("questions", []) or []
        reports: list[StressTestReport] = []
        for idx, ref in enumerate(refs):
            code = getattr(ref, "code", "") if ref is not None else ""
            if not code:
                reports.append(StressTestReport())
                continue
            question = questions[idx] if idx < len(questions) and isinstance(questions[idx], dict) else None
            reports.append(stress_test_reference(code, question=question))
        context.artifacts["stress_reports"] = reports
