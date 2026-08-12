"""Coverage Analyzer (Layer 4).

Measures how thoroughly a test suite exercises the reference solution.
Statement coverage is recorded from ``line`` trace events; branch coverage is
recorded from ``opcode`` trace events that observe conditional jumps being
taken (Python 3.11 uses ``POP_JUMP_FORWARD/BACKWARD_IF_*``). Both are computed
with the standard library only — no third-party ``coverage`` package required.
Execution is in-process because the analyzed code is the platform's own trusted
reference solution.
"""

from __future__ import annotations

import dis
import io
import sys
from dataclasses import dataclass, field
from types import CodeType

_REFERENCE_FILENAME = "<coverage_reference>"


@dataclass
class BranchRecord:
    """A conditional jump site and whether it was observed executing."""

    name: str
    opname: str
    offset: int
    hit: bool = False


@dataclass
class CoverageReport:
    """Result of measuring statement and branch coverage of a reference."""

    statements_total: int = 0
    statements_hit: int = 0
    branches_total: int = 0
    branches_hit: int = 0
    uncovered_lines: list[int] = field(default_factory=list)
    executions: int = 0

    @property
    def statement_coverage(self) -> float:
        if self.statements_total <= 0:
            return 0.0
        return round(100.0 * self.statements_hit / self.statements_total, 2)

    @property
    def branch_coverage(self) -> float:
        if self.branches_total <= 0:
            return 0.0
        return round(100.0 * self.branches_hit / self.branches_total, 2)

    @property
    def covered(self) -> bool:
        return self.statement_coverage == 100.0 and self.branch_coverage == 100.0


def _code_objects(module: CodeType):
    """Yield the module and every nested function/class code object."""
    yield module
    for constant in module.co_consts:
        if isinstance(constant, CodeType):
            yield from _code_objects(constant)


def _branch_site_lines(code_object: CodeType) -> tuple[set[int], dict[tuple[str, int], BranchRecord]]:
    """Collect executable lines and conditional-jump sites across all code objects.

    Branch sites are keyed by ``(code name, bytecode offset)`` because offsets
    restart inside each nested code object.
    """
    executable: set[int] = set()
    sites: dict[tuple[str, int], BranchRecord] = {}
    for code in _code_objects(code_object):
        try:
            instructions = dis.get_instructions(code)
        except Exception:  # noqa: BLE001 - introspection must never crash a build
            continue
        name = code.co_qualname if hasattr(code, "co_qualname") else code.co_name
        for instruction in instructions:
            if instruction.starts_line:
                executable.add(instruction.starts_line)
            opname = instruction.opname
            if "JUMP_IF" in opname or opname.startswith("POP_JUMP_"):
                sites[(name, instruction.offset)] = BranchRecord(
                    name=name, opname=opname, offset=instruction.offset
                )
    return executable, sites


def measure_coverage(
    code: str,
    test_cases: list[dict],
    timeout_hits: int = 500_000,
) -> CoverageReport:
    """Measure statement and branch coverage while running ``code`` per case.

    Each test case is executed once with its ``input`` on stdin; ``line`` and
    ``opcode`` trace events accumulate coverage across all executions.
    """
    report = CoverageReport(executions=len(test_cases))
    try:
        compiled = compile(code, _REFERENCE_FILENAME, "exec")
    except SyntaxError:
        return report
    if not test_cases:
        return report

    executable_lines, branches = _branch_site_lines(compiled)
    lines_hit: set[int] = set()
    branch_hits: set[tuple[str, int]] = set()

    def trace(frame, event, arg):  # noqa: ARG001 - arg is required by the trace API
        if frame.f_code.co_filename != _REFERENCE_FILENAME:
            return None
        if event == "line":
            lines_hit.add(frame.f_lineno)
        elif event == "opcode":
            name = frame.f_code.co_qualname if hasattr(frame.f_code, "co_qualname") else frame.f_code.co_name
            branch_hits.add((name, frame.f_lasti))
        frame.f_trace_opcodes = True
        return trace

    previous_trace = sys.gettrace()
    sys.settrace(trace)
    try:
        for case in test_cases:
            namespace: dict = {"__name__": "__main__"}
            previous_stdin = sys.stdin
            previous_stdout = sys.stdout
            sys.stdin = io.StringIO(str(case.get("input", "")) + "\n")
            sys.stdout = io.StringIO()
            try:
                exec(compiled, namespace)  # noqa: S102 - trusted reference execution
            except (SystemExit, Exception):  # noqa: BLE001 - coverage ignores runtime failures
                pass
            finally:
                sys.stdin = previous_stdin
                sys.stdout = previous_stdout
    finally:
        sys.settrace(previous_trace)

    report.statements_total = len(executable_lines)
    report.statements_hit = len(lines_hit)
    report.branches_total = len(branches)
    report.branches_hit = sum(1 for key in branches if key in branch_hits)
    report.uncovered_lines = sorted(executable_lines - lines_hit)
    return report


class CoverageAnalyzer:
    """High-level coverage gate for a reference solution and its test cases."""

    def measure(self, reference: str, test_cases: list[dict] | None = None) -> CoverageReport:
        """Measure coverage of ``reference`` over ``test_cases`` ([] = runtime only)."""
        return measure_coverage(reference, list(test_cases or []))

    def gate(
        self, reference: str, test_cases: list[dict], min_statement: float = 80.0
    ) -> tuple[bool, CoverageReport]:
        """Return ``(accepted, report)``; acceptance requires statement coverage."""
        report = self.measure(reference, test_cases)
        return report.statement_coverage >= min_statement, report