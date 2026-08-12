"""Compilation Validator (Layer 4).

Deterministically verifies that generated Python code is syntactically valid
and executable before it is accepted into a package. Uses the standard
``compile`` builtin and ``ast`` so syntax errors carry precise line and
message details with no external compiler.
"""

from __future__ import annotations

import ast
import py_compile
import tempfile
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class SyntaxIssue:
    """A single syntax problem found in candidate code."""

    line: int
    message: str
    kind: str = "syntax"


@dataclass
class CompilationResult:
    """Outcome of compiling candidate code."""

    code: str
    valid: bool
    issues: list[SyntaxIssue] = field(default_factory=list)
    bytecode_size: int = 0

    @property
    def syntax_valid(self) -> bool:
        return self.valid


def _compile(code: str) -> tuple[bool, list[SyntaxIssue], int]:
    try:
        compiled = compile(code, "<generated_solution>", "exec")
        return True, [], sum(
            len(constant.co_code) if hasattr(constant, "co_code") else 0
            for constant in compiled.co_consts
        )
    except SyntaxError as err:
        message = err.msg or "invalid syntax"
        if err.lineno is not None:
            message = f"line {err.lineno}: {message}"
        if err.text:
            message += f" ({err.text.strip()})"
        return False, [SyntaxIssue(line=err.lineno or 0, message=message)], 0
    except (ValueError, TypeError, OverflowError) as err:
        return False, [SyntaxIssue(line=0, message=str(err))], 0


def compile_python(code: str) -> CompilationResult:
    """Compile candidate Python code; return validity, issues, and bytecode size."""
    code = code or ""
    try:
        valid, issues, bytecode_size = _compile(code)
    except Exception as exc:  # noqa: BLE001 - any unexpected failure is reported
        return CompilationResult(code=code, valid=False, issues=[SyntaxIssue(0, str(exc))])
    return CompilationResult(code=code, valid=valid, issues=issues, bytecode_size=bytecode_size)


def inspect_syntax(code: str) -> list[str]:
    """Return human-readable syntax/diagnostic messages for candidate code."""
    issues = compile_python(code).issues
    return [f"[{issue.kind}] {issue.message}" for issue in issues]


def _py_compile_check(code: str) -> bool:
    """Belt-and-suspenders check: write to a temp file and run ``py_compile``."""
    try:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as tmp:
            tmp.write(code)
            tmp_path = tmp.name
        try:
            py_compile.compile(tmp_path, doraise=True)
            return True
        finally:
            Path(tmp_path).unlink(missing_ok=True)
    except (py_compile.PyCompileError, OSError):
        return False


def is_executable(code: str) -> bool:
    """True when the code both compiles and passes a ``py_compile`` run."""
    return compile_python(code).valid and _py_compile_check(code)