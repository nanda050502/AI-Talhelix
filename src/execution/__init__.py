"""Execution layer: deterministic code execution and quality gates.

Compilation validation, coverage analysis, and test execution for generated
code. Kept intentionally standard-library-only so quality gates run anywhere
without external services.
"""

from src.execution.compiler import CompilationResult, compile_python, inspect_syntax
from src.execution.coverage import (
    BranchRecord,
    CoverageAnalyzer,
    CoverageReport,
    measure_coverage,
)

__all__ = [
    "BranchRecord",
    "CompilationResult",
    "CoverageAnalyzer",
    "CoverageReport",
    "compile_python",
    "inspect_syntax",
    "measure_coverage",
]