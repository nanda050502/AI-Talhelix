"""Curated problem knowledge base.

Offline ground truth for the "websearch" research role: when no live search
provider is configured, this library is the authoritative source that maps a
referenced problem (LeetCode id, title, or topic keywords) to its full
profile — statement, input/output format, constraints, examples, verified
reference solution, and test inputs. The research stage consults this library
first, exactly as the coding-expert and testing roles consume the profile it
returns.
"""

from __future__ import annotations

import re
from typing import Any

_NQUEENS = "N-Queens (LeetCode 51)"
_TWOSUM = "Two Sum (LeetCode 1)"
_LCA236 = "Lowest Common Ancestor of a Binary Tree (LeetCode 236)"
_PASSWORD_CHECKER = "Password Strength Checker (Easy)"

_PROBLEM_LIBRARY: dict[str, dict[str, Any]] = {
    "n-queens": {
        "id": "51",
        "slug": "n-queens",
        "title": _NQUEENS,
        "topics": ["Backtracking", "Recursion"],
        "difficulty": "HARD",
        "description": (
            "The n-queens puzzle is the problem of placing n queens on an n x n chessboard "
            "such that no two queens attack each other.\n\n"
            "Given an integer N, return the total number of distinct solutions to the n-queens puzzle.\n\n"
            "Implement `solve_n_queens(n)`. A fixed driver harness reads N from standard input "
            "and prints `Total Solutions: <value>`. Do not modify the driver harness."
        ),
        "input_format": "A single line containing an integer N.",
        "output_format": "A single line: Total Solutions: <value>",
        "constraints": ["1 <= N <= 9", "Time Limit: 2.0 seconds"],
        "examples": [
            {
                "input": "4",
                "output": "Total Solutions: 2",
                "explanation": "For N=4, 2 distinct solutions exist.",
            },
            {
                "input": "1",
                "output": "Total Solutions: 1",
                "explanation": "For N=1, 1 solution exists.",
            },
        ],
        "reference": (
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
        ),
        "algorithm": "Backtracking",
        "complexity": "O(N!) worst case",
        "test_inputs": [
            ("1", "minimum input"),
            ("2", "no valid solution"),
            ("3", "no valid solution (boundary)"),
            ("4", "sample-adjacent boundary"),
            ("8", "maximum practical input"),
            ("9", "recursion limit worst case"),
        ],
    },
    "two-sum": {
        "id": "1",
        "slug": "two-sum",
        "title": _TWOSUM,
        "topics": ["Array", "Hash Table"],
        "difficulty": "EASY",
        "description": (
            "Given an array of integers nums and an integer target, return indices of the two "
            "numbers such that they add up to target.\n\n"
            "You may assume that each input has exactly one solution, and you may not use the "
            "same element twice.\n\n"
            "The first line contains N and Target. The next line contains N integers. Print the "
            "two indices separated by a space, or -1 -1 if no pair exists."
        ),
        "input_format": "First line: N Target. Second line: N space-separated integers.",
        "output_format": "Two indices separated by a space, or -1 -1.",
        "constraints": ["2 <= N <= 10^5", "-10^9 <= Target <= 10^9"],
        "examples": [
            {
                "input": "2 6\n3 3",
                "output": "0 1",
                "explanation": "Both 3s sum to 6 at indices 0 and 1.",
            },
            {"input": "4 9\n2 7 11 15", "output": "0 1", "explanation": "2 + 7 = 9."},
        ],
        "reference": (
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
        ),
        "algorithm": "Hash table lookup",
        "complexity": "O(N)",
        "test_inputs": [
            ("2 6\n3 3", "duplicate values"),
            ("2 -10\n-10 -20", "boundary/negative values"),
            ("4 0\n-5 -2 2 5", "zero target"),
            ("2 1000000000\n1000000000 0", "overflow risk"),
            ("1 5\n5", "minimum input"),
            ("4 99\n1 2 3 4", "no valid combination"),
        ],
    },
    "lowest-common-ancestor-of-a-binary-tree": {
        "id": "236",
        "slug": "lowest-common-ancestor-of-a-binary-tree",
        "title": _LCA236,
        "topics": ["Tree", "Depth-First Search"],
        "difficulty": "MEDIUM",
        "description": (
            "Given a binary tree, find the lowest common ancestor (LCA) of two given nodes in the tree.\n\n"
            "The lowest common ancestor is the lowest node that has both p and q as descendants "
            "(a node is allowed to be a descendant of itself).\n\n"
            "The tree is serialized as level order: the first line contains N, P, and Q — the "
            "number of nodes and the values of the two target nodes. The second line contains N "
            "level-order node values where 0 means null. Print the value of the lowest common ancestor."
        ),
        "input_format": (
            "First line: N P Q (number of nodes, target P, target Q).\n"
            "Second line: N space-separated level-order node values (0 = null)."
        ),
        "output_format": "A single integer: the value of the lowest common ancestor.",
        "constraints": [
            "2 <= N <= 10^5",
            "-10^9 <= Node.val <= 10^9",
            "All Node.val are unique",
            "P != Q",
            "P and Q exist in the tree",
        ],
        "examples": [
            {
                "input": "11 5 1\n3 5 1 6 2 0 8 0 0 7 4",
                "output": "3",
                "explanation": "The LCA of nodes 5 and 1 is 3.",
            },
            {
                "input": "11 5 4\n3 5 1 6 2 0 8 0 0 7 4",
                "output": "5",
                "explanation": "The LCA of nodes 5 and 4 is 5, since a node is a descendant of itself.",
            },
            {
                "input": "2 1 2\n1 2",
                "output": "1",
                "explanation": "The LCA of nodes 1 and 2 is 1.",
            },
        ],
        "reference": (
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
        ),
        "algorithm": "Depth-First Search",
        "complexity": "O(N)",
        "test_inputs": [
            ("2 1 2\n1 2", "minimum input (two nodes)"),
            ("3 2 3\n1 2 3", "chain LCA is root"),
            ("5 6 2\n3 5 1 6 2", "one node is ancestor of the other"),
            ("7 4 6\n1 2 3 4 5 6 7", "deepest internal node"),
            ("3 2 1\n1 2 3", "LCA is root, right-heavy"),
        ],
    },
    "password-strength-checker": {
        "id": "pwc-101",
        "slug": "password-strength-checker",
        "title": _PASSWORD_CHECKER,
        "topics": ["String", "Conditional Logic"],
        "difficulty": "EASY",
        "description": (
            "A website requires users to set a secure password. A password is considered "
            "strong if it meets ALL of the following conditions:\n"
            "- It contains at least 8 characters.\n"
            "- It contains at least one uppercase English letter.\n"
            "- It contains at least one lowercase English letter.\n"
            "- It contains at least one digit.\n\n"
            "Given a password, determine whether it is strong or weak.\n\n"
            "Implement `solution(data)`. The driver harness reads the password from "
            "standard input and prints either `Strong Password` or `Weak Password`. "
            "Do not modify the driver harness."
        ),
        "input_format": "A single line containing the password string.",
        "output_format": "Print one of the following:\nStrong Password\nor\nWeak Password",
        "constraints": [
            "1 <= len(password) <= 100",
            "Password consists of printable ASCII characters",
        ],
        "examples": [
            {
                "input": "Python123",
                "output": "Strong Password",
                "explanation": "8+ chars with uppercase, lowercase, and digit.",
            },
            {"input": "abc123", "output": "Weak Password", "explanation": "No uppercase letter."},
            {
                "input": "PASSWORD",
                "output": "Weak Password",
                "explanation": "No lowercase letter or digit.",
            },
        ],
        "reference": (
            "def solution(data):\n"
            "    password = data[0]\n"
            "    strong = (\n"
            "        len(password) >= 8\n"
            "        and any(c.isupper() for c in password)\n"
            "        and any(c.islower() for c in password)\n"
            "        and any(c.isdigit() for c in password)\n"
            "    )\n"
            "    return 'Strong Password' if strong else 'Weak Password'\n\n"
            "# DO NOT CHANGE THE CODE BELOW\n"
            "if __name__ == '__main__':\n"
            "    import sys\n"
            "    input_data = sys.stdin.read().split()\n"
            "    if input_data:\n"
            "        print(solution(input_data))\n"
        ),
        "algorithm": "String scanning",
        "complexity": "O(L) where L = len(password)",
        "test_inputs": [
            ("Python123", "strong: meets all four conditions"),
            ("abc123", "weak: missing uppercase"),
            ("PASSWORD", "weak: missing lowercase and digit"),
            ("WeakPass1", "weak: missing digit (9 chars)"),
            ("12345678", "weak: digits only"),
            ("AbcdEf12", "strong: boundary length 8 with all classes"),
            ("a", "minimum single-character input"),
        ],
    },
}


def _slugify(text: str) -> str:
    lowered = text.lower()
    return re.sub(r"[^a-z0-9]+", "-", lowered).strip("-")


def lookup_problem(text: str) -> dict[str, Any] | None:
    """Find the curated problem matching a referenced id, title, or keywords."""
    lowered = text.lower()
    for key, profile in _PROBLEM_LIBRARY.items():
        pid = profile["id"]
        title = profile["title"].lower()
        id_in_marker = re.search(
            rf"(?:leetcode|problem|task|item|#)\s*[#:.\s]*{re.escape(pid)}(?!\d)", lowered
        )
        id_in_colon = re.search(rf"(?<!\d){re.escape(pid)}(?!\d)\s*:", lowered)
        if id_in_marker or id_in_colon or key in lowered or title in lowered:
            return profile
    if "n queen" in lowered or "nqueen" in lowered or "n-queen" in lowered:
        return _PROBLEM_LIBRARY["n-queens"]
    if "lowest common ancestor" in lowered or "lca" in lowered:
        return _PROBLEM_LIBRARY["lowest-common-ancestor-of-a-binary-tree"]
    if "two sum" in lowered:
        return _PROBLEM_LIBRARY["two-sum"]
    if "password strength" in lowered:
        return _PROBLEM_LIBRARY["password-strength-checker"]
    return None


def all_problem_slugs() -> list[str]:
    return list(_PROBLEM_LIBRARY.keys())


__all__ = [
    "all_problem_slugs",
    "lookup_problem",
]
