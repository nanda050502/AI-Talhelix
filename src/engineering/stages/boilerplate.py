"""Boilerplate engineering.

Owns exactly one artifact: executable starter code per language. Preserves the
v1 deterministic starter templates (including the N-Queens driver harness)
until a reference-solution-driven boilerplate stage replaces them in Phase 3.
"""

from __future__ import annotations

from typing import Any

from src.engineering.stages.base import EngineeringStage, StageContext


def _output_label(output_format: str) -> str:
    """Extract the literal result label (e.g. ``Students In Progress:``) from an output contract.

    The generic starter harness must print the same label the reference prints,
    otherwise a correct candidate solution fails every test purely because the
    harness dropped the label prefix. Returns ``""`` when the contract has no
    labeled value (bare output such as ``Strong Password``).
    """
    if not output_format:
        return ""
    pos = output_format.find("<value>")
    if pos < 0:
        return ""
    before = output_format[:pos]
    if "`" in before:
        before = before.split("`")[-1]
    before = before.rstrip()
    if before.endswith(":"):
        before = before[:-1].rstrip()
    before = before.strip()
    if before.rstrip(".") and ":" in before:
        before = before.rsplit(":", 1)[-1].strip()
    return before


def build_starter_codes(
    title: str,
    languages: list[str],
    output_format: str = "",
) -> list[dict[str, Any]]:
    """Generate non-empty, clean starter code templates for each language."""
    results: list[dict[str, Any]] = []
    clean_title = title.lower()
    is_nqueen = any(k in clean_title for k in ["n_queen", "n-queen", "n queen", "51"])
    is_lca = any(k in clean_title for k in ["lowest common ancestor", "lca", "236"])
    label = _output_label(output_format)
    print_label = f"{label}: " if label else ""

    for lang in languages:
        clean_lang = lang.lower().strip()
        if is_nqueen:
            if clean_lang in ("python", "py"):
                code = (
                    "def solve_n_queens(n: int) -> int:\n"
                    '    """return total number of distinct N-Queens solutions."""\n'
                    "    # WRITE YOUR CODE HERE ONLY\n"
                    "    return 0\n\n"
                    "# DO NOT CHANGE THE CODE BELOW\n"
                    'if __name__ == "__main__":\n'
                    "    import sys\n"
                    "    data = sys.stdin.read().split()\n"
                    "    if data:\n"
                    "        n = int(data[0])\n"
                    '        print("Total Solutions:", solve_n_queens(n))\n'
                )
            elif clean_lang in ("java",):
                code = (
                    "import java.util.*;\n\n"
                    "public class Main {\n"
                    "    // WRITE YOUR CODE HERE ONLY\n"
                    "    public static int solveNQueens(int n) {\n"
                    "        return 0;\n"
                    "    }\n\n"
                    "    /* DO NOT CHANGE THE CODE BELOW */\n"
                    "    public static void main(String[] args) {\n"
                    "        Scanner sc = new Scanner(System.in);\n"
                    "        if (sc.hasNextInt()) {\n"
                    "            int n = sc.nextInt();\n"
                    '            System.out.println("Total Solutions: " + solveNQueens(n));\n'
                    "        }\n"
                    "        sc.close();\n"
                    "    }\n"
                    "}\n"
                )
            elif clean_lang in ("cpp", "c++"):
                code = (
                    "#include <iostream>\n"
                    "using namespace std;\n\n"
                    "int solveNQueens(int n) {\n"
                    "    // WRITE YOUR CODE HERE ONLY\n"
                    "    return 0;\n"
                    "}\n\n"
                    "/* DO NOT CHANGE THE CODE BELOW */\n"
                    "int main() {\n"
                    "    int n;\n"
                    "    if (cin >> n) {\n"
                    '        cout << "Total Solutions: " << solveNQueens(n) << "\\n";\n'
                    "    }\n"
                    "    return 0;\n"
                    "}\n"
                )
            else:
                code = f"// Solution template for {title} in {clean_lang}\n"
        elif is_lca:
            if clean_lang in ("python", "py"):
                code = (
                    "class Node:\n"
                    "    def __init__(self, val=0, left=None, right=None):\n"
                    "        self.val = val\n"
                    "        self.left = left\n"
                    "        self.right = right\n\n"
                    "def lowest_common_ancestor(root, p, q):\n"
                    "    # WRITE YOUR CODE HERE ONLY\n"
                    "    return None\n\n"
                    "# DO NOT CHANGE THE CODE BELOW\n"
                    "import sys\n"
                    "def build_tree(values):\n"
                    "    from collections import deque\n"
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
                    "def main():\n"
                    "    data = sys.stdin.read().split()\n"
                    "    if not data:\n"
                    "        return\n"
                    "    n = int(data[0]); p = int(data[1]); q = int(data[2])\n"
                    "    vals = [int(x) for x in data[3 : 3 + n]]\n"
                    "    root = build_tree(vals)\n"
                    "    ans = lowest_common_ancestor(root, p, q)\n"
                    "    print(ans.val if ans else -1)\n\n"
                    "if __name__ == '__main__':\n"
                    "    main()\n"
                )
            else:
                code = f"// Solution template for {title} in {clean_lang}\n"
        elif clean_lang in ("python", "py"):
            if label:
                code = (
                    "def solution(data):\n"
                    "    # WRITE YOUR CODE HERE\n"
                    "    return 0\n\n"
                    "# DO NOT CHANGE THE CODE BELOW\n"
                    "if __name__ == '__main__':\n"
                    "    import sys\n"
                    "    input_data = sys.stdin.read().split()\n"
                    "    if input_data:\n"
                    f'        print("{print_label}" + str(solution(input_data)))\n'
                )
            else:
                code = (
                    "def solution(data):\n"
                    "    # WRITE YOUR CODE HERE\n"
                    "    return 0\n\n"
                    "# DO NOT CHANGE THE CODE BELOW\n"
                    "if __name__ == '__main__':\n"
                    "    import sys\n"
                    "    input_data = sys.stdin.read().split()\n"
                    "    if input_data:\n"
                    "        print(solution(input_data))\n"
                )
        elif clean_lang in ("java",):
            if label:
                code = (
                    "import java.util.*;\n\n"
                    "public class Main {\n"
                    "    public static int solution(Scanner sc) {\n"
                    "        // WRITE YOUR CODE HERE\n"
                    "        return 0;\n"
                    "    }\n\n"
                    "    /* DO NOT CHANGE THE CODE BELOW */\n"
                    "    public static void main(String[] args) {\n"
                    "        Scanner sc = new Scanner(System.in);\n"
                    f'        System.out.println("{print_label}" + solution(sc));\n'
                    "        sc.close();\n"
                    "    }\n"
                    "}\n"
                )
            else:
                code = (
                    "import java.util.*;\n\n"
                    "public class Main {\n"
                    "    public static int solution(Scanner sc) {\n"
                    "        // WRITE YOUR CODE HERE\n"
                    "        return 0;\n"
                    "    }\n\n"
                    "    /* DO NOT CHANGE THE CODE BELOW */\n"
                    "    public static void main(String[] args) {\n"
                    "        Scanner sc = new Scanner(System.in);\n"
                    "        System.out.println(solution(sc));\n"
                    "        sc.close();\n"
                    "    }\n"
                    "}\n"
                )
        elif clean_lang in ("cpp", "c++"):
            if label:
                code = (
                    "#include <bits/stdc++.h>\n"
                    "using namespace std;\n\n"
                    "int solution() {\n"
                    "    // WRITE YOUR CODE HERE\n"
                    "    return 0;\n"
                    "}\n\n"
                    "/* DO NOT CHANGE THE CODE BELOW */\n"
                    "int main() {\n"
                    "    ios_base::sync_with_stdio(false);\n"
                    "    cin.tie(NULL);\n"
                    f'    cout << "{print_label}" << solution() << "\\n";\n'
                    "    return 0;\n"
                    "}\n"
                )
            else:
                code = (
                    "#include <bits/stdc++.h>\n"
                    "using namespace std;\n\n"
                    "int solution() {\n"
                    "    // WRITE YOUR CODE HERE\n"
                    "    return 0;\n"
                    "}\n\n"
                    "/* DO NOT CHANGE THE CODE BELOW */\n"
                    "int main() {\n"
                    "    ios_base::sync_with_stdio(false);\n"
                    "    cin.tie(NULL);\n"
                    '    cout << solution() << "\\n";\n'
                    "    return 0;\n"
                    "}\n"
                )
        else:
            code = f"// Solution template for {title} in {clean_lang}\n"
        results.append({"language": clean_lang, "code": code})

    if not results:
        results.append({"language": "python", "code": "def solution():\n    pass\n"})
    return results


class BoilerplateStage(EngineeringStage):
    """Produce starter code for every question in the artifact set."""

    name = "boilerplate"

    def run(self, context: StageContext) -> None:
        questions: list[dict] = context.artifacts.get("questions", [])
        languages = context.variables.get("languages", []) or ["python", "java", "cpp"]
        for question in questions:
            if isinstance(question, dict) and not question.get("starter_codes"):
                question["starter_codes"] = build_starter_codes(
                    str(question.get("question_title", "")),
                    languages,
                    str(question.get("output_format", "")),
                )
        context.artifacts["starter_codes"] = [
            q.get("starter_codes", []) for q in questions if isinstance(q, dict)
        ]
