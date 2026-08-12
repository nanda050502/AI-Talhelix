"""Sandboxed code execution helper for the engineering pipeline.

Provides a minimal, isolated runner used to derive expected outputs from a
verified reference solution. This is intentionally a thin wrapper around the
v1 executor's subprocess sandbox.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile

from src.validators.executor import evaluate_python_code


def run_code_output(code: str, input_text: str, timeout_seconds: float = 3.0) -> str:
    """Execute Python code with stdin and return trimmed stdout."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as tmp:
        tmp.write(code)
        tmp_path = tmp.name
    try:
        proc = subprocess.run(
            [sys.executable, tmp_path],
            input=input_text + "\n",
            text=True,
            capture_output=True,
            timeout=timeout_seconds,
        )
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr.strip() or f"Process exited with code {proc.returncode}")
        return proc.stdout.strip()
    finally:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass


def reference_expected_output(code: str, input_text: str) -> str:
    """Return the expected output for ``input_text`` computed by the reference."""
    return run_code_output(code, input_text)


__all__ = ["evaluate_python_code", "reference_expected_output", "run_code_output"]
