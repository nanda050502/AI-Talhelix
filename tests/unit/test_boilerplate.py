"""Tests for boilerplate engineering integrity (P0: starter codes must not leak solutions)."""

from __future__ import annotations

from src.engineering.stages.boilerplate import build_starter_codes

_NQUEEN_TITLE = "N-Queens Problem (LeetCode 51)"


def _code_for(title: str, language: str) -> str:
    starters = build_starter_codes(title, [language])
    assert len(starters) == 1
    return starters[0]["code"]


def test_python_nqueens_starter_does_not_contain_solution():
    code = _code_for(_NQUEEN_TITLE, "python")
    assert "cols.add" not in code
    assert "pos_diag" not in code
    assert "neg_diag" not in code
    assert "def backtrack" not in code
    assert "WRITE YOUR CODE HERE ONLY" in code
    assert "return 0" in code


def test_java_nqueens_starter_does_not_contain_solution():
    code = _code_for(_NQUEEN_TITLE, "java")
    assert "cols.add" not in code
    assert "posDiag" not in code
    assert "negDiag" not in code
    assert "backtrack(" not in code
    assert "WRITE YOUR CODE HERE ONLY" in code


def test_cpp_nqueens_starter_does_not_contain_solution():
    code = _code_for(_NQUEEN_TITLE, "cpp")
    assert "cols.insert" not in code
    assert "posDiag" not in code
    assert "negDiag" not in code
    assert "backtrack(" not in code
    assert "WRITE YOUR CODE HERE ONLY" in code


def test_nqueens_starter_preserves_driver_harness():
    for lang in ("python", "java", "cpp"):
        code = _code_for(_NQUEEN_TITLE, lang)
        assert "DO NOT CHANGE THE CODE BELOW" in code
        assert "Total Solutions" in code


def test_nqueens_starter_code_compiles_as_python():
    code = _code_for(_NQUEEN_TITLE, "python")
    # compile() mirrors the validator's executability check
    compile(code, "<starter>", "exec")
