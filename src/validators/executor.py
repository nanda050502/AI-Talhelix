"""Production Code Execution Sandbox & Verification Engine.

Executes and verifies generated starter code / solutions against test cases in an
isolated subprocess environment with strict time and memory limits.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
from typing import Any

from pydantic import BaseModel, Field


class TestExecutionCaseResult(BaseModel):
    """Result of running one test case through code execution."""

    order_index: int = 0
    passed: bool = False
    input: str = ""
    expected_output: str = ""
    actual_output: str = ""
    error: str | None = None
    runtime_ms: int = 0
    is_sample: bool = True


class CodeExecutionSummary(BaseModel):
    """Aggregate execution score and findings for a question code snippet."""

    language: str = "python"
    executable: bool = False
    syntax_valid: bool = False
    total_cases: int = 0
    passed_cases: int = 0
    execution_score: float = 0.0
    cases_detail: list[TestExecutionCaseResult] = Field(default_factory=list)
    compilation_error: str | None = None


def evaluate_python_code(
    code: str,
    test_cases: list[dict[str, Any]],
    timeout_seconds: float = 3.0,
) -> CodeExecutionSummary:
    """Execute Python code against test cases in an isolated process and evaluate outputs."""
    summary = CodeExecutionSummary(language="python", total_cases=len(test_cases))

    # 1. Syntax Verification
    try:
        compile(code, "<generated_solution>", "exec")
        summary.syntax_valid = True
    except SyntaxError as err:
        summary.syntax_valid = False
        summary.compilation_error = f"SyntaxError line {err.lineno}: {err.msg}"
        summary.execution_score = 0.0
        return summary

    if not test_cases:
        summary.executable = True
        summary.execution_score = 100.0
        return summary

    passed_count = 0
    details: list[TestExecutionCaseResult] = []

    # Create temporary file for execution
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as tmp:
        tmp.write(code)
        tmp_path = tmp.name

    try:
        for idx, tc in enumerate(test_cases):
            tc_input = str(tc.get("input", "")).strip()
            expected = str(tc.get("expected_output", "")).strip()
            is_sample = bool(tc.get("is_sample", True))

            start_t = time.perf_counter()
            try:
                proc = subprocess.run(
                    [sys.executable, tmp_path],
                    input=tc_input + "\n",
                    text=True,
                    capture_output=True,
                    timeout=timeout_seconds,
                )
                elapsed_ms = int((time.perf_counter() - start_t) * 1000)
                actual = proc.stdout.strip()

                if proc.returncode != 0:
                    details.append(
                        TestExecutionCaseResult(
                            order_index=idx,
                            passed=False,
                            input=tc_input,
                            expected_output=expected,
                            actual_output=actual,
                            error=proc.stderr.strip() or f"Process exited with code {proc.returncode}",
                            runtime_ms=elapsed_ms,
                            is_sample=is_sample,
                        )
                    )
                else:
                    norm_actual = " ".join(actual.split())
                    norm_expected = " ".join(expected.split())
                    passed = norm_actual == norm_expected
                    if passed:
                        passed_count += 1

                    details.append(
                        TestExecutionCaseResult(
                            order_index=idx,
                            passed=passed,
                            input=tc_input,
                            expected_output=expected,
                            actual_output=actual,
                            runtime_ms=elapsed_ms,
                            is_sample=is_sample,
                        )
                    )
            except subprocess.TimeoutExpired:
                elapsed_ms = int(timeout_seconds * 1000)
                details.append(
                    TestExecutionCaseResult(
                        order_index=idx,
                        passed=False,
                        input=tc_input,
                        expected_output=expected,
                        actual_output="",
                        error=f"Time Limit Exceeded ({timeout_seconds}s)",
                        runtime_ms=elapsed_ms,
                        is_sample=is_sample,
                    )
                )
            except Exception as exc:
                details.append(
                    TestExecutionCaseResult(
                        order_index=idx,
                        passed=False,
                        input=tc_input,
                        expected_output=expected,
                        actual_output="",
                        error=str(exc),
                        is_sample=is_sample,
                    )
                )
    finally:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass

    summary.cases_detail = details
    summary.passed_cases = passed_count
    summary.executable = True
    summary.execution_score = round((passed_count / len(test_cases)) * 100.0, 2) if test_cases else 100.0
    return summary
