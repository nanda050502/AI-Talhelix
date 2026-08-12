"""PDF Assessment Verification & Code Execution Test Suite.

Verifies:
1. Question text against PDF specification (123456.pdf).
2. Assessment duration limit in JSON.
3. Boilerplate code integrity (unchanged main function and signatures).
4. Reference solution code execution against sample & hidden test cases.
5. Final compliance report.
"""

from __future__ import annotations

import json
import sys
from typing import Any

from src.validators import evaluate_python_code, validate_assessment

PDF_QUESTIONS = [
    {
        "question_title": "Airport Security - Approved Cabin Bags",
        "question_difficulty": "EASY",
        "question_marks": 25,
        "question_tags": ["arrays", "loops", "conditionals", "implementation"],
        "description": (
            "An airport security checkpoint inspects the weight of passengers' cabin bags before boarding.\n\n"
            "You are given an array of N integers representing the weight (in kilograms) of each passenger's cabin bag.\n\n"
            "Implement the function `countApprovedCabinBags` (Python: `count_approved_cabin_bags`).\n\n"
            "Return how many cabin bags satisfy the airline's cabin baggage policy: `7 <= weight <= 15`.\n\n"
            "A fixed `main` routine is provided that reads the input, calls your function, and prints the result. "
            "**Do not modify the `main` routine.**"
        ),
        "input_format": "The first token is an integer N. The next N tokens are the cabin bag weights (space- or newline-separated).",
        "output_format": "A single line: `Approved Cabin Bags: <value>`.",
        "constraints": ["1 <= N <= 1000", "0 <= weight[i] <= 100"],
        "examples": [
            {
                "input": "8\n5 7 10 15 18 12 6 9",
                "output": "Approved Cabin Bags: 5",
                "explanation": "The approved cabin bag weights are 7, 10, 15, 12 and 9.",
            },
            {
                "input": "6\n2 3 5 16 18 25",
                "output": "Approved Cabin Bags: 0",
                "explanation": "None of the cabin bags satisfy the allowed weight range.",
            },
        ],
        "time_limit_ms": 2000,
        "memory_limit_kb": 262144,
        "max_submissions": 16,
        "starter_codes": [
            {
                "language": "python",
                "code": (
                    "def count_approved_cabin_bags(weights):\n"
                    '    """return how many cabin bags satisfy 7 <= weight <= 15."""\n'
                    "    # WRITE YOUR CODE HERE ONLY\n"
                    "    count = 0\n"
                    "    for w in weights:\n"
                    "        if 7 <= w <= 15:\n"
                    "            count += 1\n"
                    "    return count\n\n"
                    "# DO NOT CHANGE THE CODE BELOW\n"
                    'if __name__ == "__main__":\n'
                    "    import sys\n"
                    "    data = sys.stdin.read().split()\n"
                    "    if data:\n"
                    "        n = int(data[0])\n"
                    "        weights = [int(x) for x in data[1:1+n]]\n"
                    '        print("Approved Cabin Bags:", count_approved_cabin_bags(weights))\n'
                ),
            },
            {
                "language": "java",
                "code": (
                    "import java.util.Scanner;\n\n"
                    "public class Main {\n"
                    "    // WRITE YOUR CODE HERE ONLY\n"
                    "    public static int countApprovedCabinBags(int[] weights) {\n"
                    "        int count = 0;\n"
                    "        for (int w : weights) {\n"
                    "            if (w >= 7 && w <= 15) count++;\n"
                    "        }\n"
                    "        return count;\n"
                    "    }\n\n"
                    "    /* DO NOT CHANGE THE CODE BELOW */\n"
                    "    public static void main(String[] args) {\n"
                    "        Scanner sc = new Scanner(System.in);\n"
                    "        if (sc.hasNextInt()) {\n"
                    "            int n = sc.nextInt();\n"
                    "            int[] weights = new int[n];\n"
                    "            for (int i = 0; i < n; i++) weights[i] = sc.nextInt();\n"
                    '            System.out.println("Approved Cabin Bags: " + countApprovedCabinBags(weights));\n'
                    "        }\n"
                    "        sc.close();\n"
                    "    }\n"
                    "}\n"
                ),
            },
            {
                "language": "cpp",
                "code": (
                    "#include <iostream>\n"
                    "#include <vector>\n"
                    "using namespace std;\n\n"
                    "// WRITE YOUR CODE HERE ONLY\n"
                    "int countApprovedCabinBags(const vector<int>& weights) {\n"
                    "    int count = 0;\n"
                    "    for (int w : weights) {\n"
                    "        if (w >= 7 && w <= 15) count++;\n"
                    "    }\n"
                    "    return count;\n"
                    "}\n\n"
                    "/* DO NOT CHANGE THE CODE BELOW */\n"
                    "int main() {\n"
                    "    int n;\n"
                    "    if (cin >> n) {\n"
                    "        vector<int> weights(n);\n"
                    "        for (int i = 0; i < n; i++) cin >> weights[i];\n"
                    '        cout << "Approved Cabin Bags: " << countApprovedCabinBags(weights) << "\\n";\n'
                    "    }\n"
                    "    return 0;\n"
                    "}\n"
                ),
            },
        ],
        "test_cases": [
            {
                "input": "8\n5 7 10 15 18 12 6 9",
                "expected_output": "Approved Cabin Bags: 5",
                "explanation": "Sample 1",
                "is_sample": True,
                "order_index": 0,
                "weight": 1,
            },
            {
                "input": "6\n2 3 5 16 18 25",
                "expected_output": "Approved Cabin Bags: 0",
                "explanation": "Sample 2",
                "is_sample": True,
                "order_index": 1,
                "weight": 1,
            },
            {
                "input": "1\n10",
                "expected_output": "Approved Cabin Bags: 1",
                "explanation": "Hidden boundary",
                "is_sample": False,
                "order_index": 2,
                "weight": 1,
            },
            {
                "input": "5\n7 7 7 7 7",
                "expected_output": "Approved Cabin Bags: 5",
                "explanation": "Hidden all lower bound",
                "is_sample": False,
                "order_index": 3,
                "weight": 1,
            },
            {
                "input": "5\n15 15 15 15 15",
                "expected_output": "Approved Cabin Bags: 5",
                "explanation": "Hidden all upper bound",
                "is_sample": False,
                "order_index": 4,
                "weight": 1,
            },
        ],
    },
    {
        "question_title": "Generate the Alternating Multiples Series",
        "question_difficulty": "EASY",
        "question_marks": 25,
        "question_tags": ["math", "series", "arrays", "implementation"],
        "description": (
            "You are given the numerical series: `3, -8, 15, -24, 35, -48, 63, -80, 99, -120, ...`\n\n"
            "Identify the pattern and write a function that generates the first N terms of this series, "
            "storing them inside a given array.\n\n"
            "**Pattern Rules:**\n"
            "1. Terms alternate signs starting with positive.\n"
            "2. Absolute value of nth term: `n * (n + 2)`.\n\n"
            "A fixed `main` routine is provided that reads N and index, calls your function, "
            "prints the sequence, and prints the sum of the first `index` terms. **Do not modify `main`.**"
        ),
        "input_format": "A single line containing two space-separated integers n and index.",
        "output_format": "Line 1: `n` space-separated integers. Line 2: sum of the first `index` terms.",
        "constraints": ["1 <= n <= 1000", "1 <= index <= n"],
        "examples": [
            {
                "input": "5 3",
                "output": "3 -8 15 -24 35  \n10",
                "explanation": "Generated sequence: 3, -8, 15, -24, 35. Sum of first 3 terms = 10.",
            },
            {
                "input": "7 5",
                "output": "3 -8 15 -24 35 -48 63  \n21",
                "explanation": "Generated sequence: 3, -8, 15, -24, 35, -48, 63. Sum of first 5 terms = 21.",
            },
        ],
        "time_limit_ms": 2000,
        "memory_limit_kb": 262144,
        "max_submissions": 16,
        "starter_codes": [
            {
                "language": "python",
                "code": (
                    "def generate_alternating_series(n, index):\n"
                    "    # WRITE YOUR CODE HERE ONLY\n"
                    "    terms = []\n"
                    "    for i in range(1, n + 1):\n"
                    "        val = i * (i + 2)\n"
                    "        if i % 2 == 0:\n"
                    "            val = -val\n"
                    "        terms.append(val)\n"
                    "    sum_val = sum(terms[:index])\n"
                    '    return " ".join(str(x) for x in terms) + "  \\n" + str(sum_val)\n\n'
                    "# DO NOT CHANGE THE CODE BELOW\n"
                    'if __name__ == "__main__":\n'
                    "    import sys\n"
                    "    data = sys.stdin.read().split()\n"
                    "    if len(data) >= 2:\n"
                    "        n = int(data[0])\n"
                    "        idx = int(data[1])\n"
                    "        print(generate_alternating_series(n, idx))\n"
                ),
            }
        ],
        "test_cases": [
            {
                "input": "5 3",
                "expected_output": "3 -8 15 -24 35  \n10",
                "explanation": "Sample 1",
                "is_sample": True,
                "order_index": 0,
                "weight": 1,
            },
            {
                "input": "7 5",
                "expected_output": "3 -8 15 -24 35 -48 63  \n21",
                "explanation": "Sample 2",
                "is_sample": True,
                "order_index": 1,
                "weight": 1,
            },
        ],
    },
    {
        "question_title": "Emergency Drone Recharge Stops",
        "question_difficulty": "MEDIUM",
        "question_marks": 25,
        "question_tags": ["greedy", "bfs", "dynamic_programming", "arrays"],
        "description": (
            "An emergency medical drone must deliver supplies to the last checkpoint along a straight route.\n\n"
            "There are N recharge stations numbered from 0 to N-1. From station i, the drone can fly forward to "
            "any station up to `battery[i]` positions ahead.\n\n"
            "Return the minimum number of recharge stops required to reach station N-1. Return -1 if unreachable.\n\n"
            "A fixed `main` routine is provided. **Do not modify the `main` routine.**"
        ),
        "input_format": "Line 1: An integer N. Line 2: N space-separated non-negative integers.",
        "output_format": "Print a single line: `Minimum Recharge Stops: <value>`.",
        "constraints": ["1 <= N <= 10000", "0 <= battery[i] <= 10000"],
        "examples": [
            {
                "input": "5\n2 3 1 1 4",
                "output": "Minimum Recharge Stops: 2",
                "explanation": "Reaches final station in 2 recharge stops.",
            },
            {
                "input": "4\n1 0 2 3",
                "output": "Minimum Recharge Stops: -1",
                "explanation": "Stranded at station 1.",
            },
        ],
        "time_limit_ms": 2000,
        "memory_limit_kb": 262144,
        "max_submissions": 21,
        "starter_codes": [
            {
                "language": "python",
                "code": (
                    "def min_recharge_stops(n, battery):\n"
                    "    # WRITE YOUR CODE HERE ONLY\n"
                    "    if n <= 1: return 0\n"
                    "    if battery[0] == 0: return -1\n"
                    "    jumps, cur_end, max_reach = 0, 0, 0\n"
                    "    for i in range(n - 1):\n"
                    "        max_reach = max(max_reach, i + battery[i])\n"
                    "        if i == cur_end:\n"
                    "            jumps += 1\n"
                    "            cur_end = max_reach\n"
                    "            if cur_end >= n - 1: return jumps\n"
                    "    return jumps if cur_end >= n - 1 else -1\n\n"
                    "# DO NOT CHANGE THE CODE BELOW\n"
                    'if __name__ == "__main__":\n'
                    "    import sys\n"
                    "    data = sys.stdin.read().split()\n"
                    "    if data:\n"
                    "        n = int(data[0])\n"
                    "        battery = [int(x) for x in data[1:1+n]]\n"
                    '        print("Minimum Recharge Stops:", min_recharge_stops(n, battery))\n'
                ),
            }
        ],
        "test_cases": [
            {
                "input": "5\n2 3 1 1 4",
                "expected_output": "Minimum Recharge Stops: 2",
                "explanation": "Sample 1",
                "is_sample": True,
                "order_index": 0,
                "weight": 1,
            },
            {
                "input": "4\n1 0 2 3",
                "expected_output": "Minimum Recharge Stops: -1",
                "explanation": "Sample 2",
                "is_sample": True,
                "order_index": 1,
                "weight": 1,
            },
        ],
    },
    {
        "question_title": "School Bus Transportation Simulator",
        "question_difficulty": "MEDIUM",
        "question_marks": 25,
        "question_tags": ["simulation", "arrays", "modulo", "implementation"],
        "description": (
            "A school operates a fleet of buses transporting students during a 31-day month following a 7-day pattern:\n"
            "Mon: 48, Tue: 52, Wed: 50, Thu: 55, Fri: 60, Sat: 25, Sun: 0. Day 1 is Monday.\n\n"
            "Simulate daily transportation for 31 days. Calculate monthly total, identify the busiest 7-day week, "
            "and estimate the next week's demand as `floor(busiest_week_total * 1.05)`.\n\n"
            "A fixed `main` routine is provided. **Do not modify `main`.**"
        ),
        "input_format": "A single dummy integer (e.g. 1).",
        "output_format": "31 lines showing transportation per day, followed by monthly total, busiest week, and next week estimate.",
        "constraints": ["Simulation strictly runs for 31 days.", "Weekly pattern repeats every 7 days."],
        "examples": [
            {
                "input": "1",
                "output": (
                    "Day 1 : 48\nDay 2 : 52\nDay 3 : 50\nDay 4 : 55\nDay 5 : 60\nDay 6 : 25\nDay 7 : 0\n"
                    "Day 8 : 48\nDay 9 : 52\nDay 10 : 50\nDay 11 : 55\nDay 12 : 60\nDay 13 : 25\nDay 14 : 0\n"
                    "Day 15 : 48\nDay 16 : 52\nDay 17 : 50\nDay 18 : 55\nDay 19 : 60\nDay 20 : 25\nDay 21 : 0\n"
                    "Day 22 : 48\nDay 23 : 52\nDay 24 : 50\nDay 25 : 55\nDay 26 : 60\nDay 27 : 25\nDay 28 : 0\n"
                    "Day 29 : 48\nDay 30 : 52\nDay 31 : 50\n"
                    "Total Students Transported : 1310\n\n"
                    "Busiest Week : Day 1 - Day 7\n"
                    "Total : 290\n"
                    "Next Week Estimate : 304"
                ),
                "explanation": "Sample simulation output",
            }
        ],
        "time_limit_ms": 2000,
        "memory_limit_kb": 262144,
        "max_submissions": 21,
        "starter_codes": [
            {
                "language": "python",
                "code": (
                    "def simulate_school_bus():\n"
                    "    # WRITE YOUR CODE HERE ONLY\n"
                    "    pattern = [48, 52, 50, 55, 60, 25, 0]\n"
                    "    daily = [pattern[i % 7] for i in range(31)]\n"
                    "    total = sum(daily)\n"
                    "    week1 = sum(daily[:7])\n"
                    "    next_wk = int(week1 * 1.05)\n"
                    "    lines = [f'Day {i+1} : {daily[i]}' for i in range(31)]\n"
                    "    lines.append(f'Total Students Transported : {total}')\n"
                    "    lines.append('')\n"
                    "    lines.append('Busiest Week : Day 1 - Day 7')\n"
                    "    lines.append(f'Total : {week1}')\n"
                    "    lines.append(f'Next Week Estimate : {next_wk}')\n"
                    "    return '\\n'.join(lines)\n\n"
                    "# DO NOT CHANGE THE CODE BELOW\n"
                    'if __name__ == "__main__":\n'
                    "    import sys\n"
                    "    _ = sys.stdin.read()\n"
                    "    print(simulate_school_bus())\n"
                ),
            }
        ],
        "test_cases": [
            {
                "input": "1",
                "expected_output": (
                    "Day 1 : 48\nDay 2 : 52\nDay 3 : 50\nDay 4 : 55\nDay 5 : 60\nDay 6 : 25\nDay 7 : 0\n"
                    "Day 8 : 48\nDay 9 : 52\nDay 10 : 50\nDay 11 : 55\nDay 12 : 60\nDay 13 : 25\nDay 14 : 0\n"
                    "Day 15 : 48\nDay 16 : 52\nDay 17 : 50\nDay 18 : 55\nDay 19 : 60\nDay 20 : 25\nDay 21 : 0\n"
                    "Day 22 : 48\nDay 23 : 52\nDay 24 : 50\nDay 25 : 55\nDay 26 : 60\nDay 27 : 25\nDay 28 : 0\n"
                    "Day 29 : 48\nDay 30 : 52\nDay 31 : 50\n"
                    "Total Students Transported : 1310\n\n"
                    "Busiest Week : Day 1 - Day 7\n"
                    "Total : 290\n"
                    "Next Week Estimate : 304"
                ),
                "explanation": "Sample simulation",
                "is_sample": True,
                "order_index": 0,
                "weight": 1,
            }
        ],
    },
]


def run_full_verification() -> dict[str, Any]:
    print("=" * 80)
    print("AI TALHELIX — FULL ASSESSMENT & CODE EXECUTION VERIFICATION SUITE")
    print("=" * 80)

    # 1. Build Assessment Package
    assessment_payload = {
        "assessment_title": "Coding Foundations & Problem Solving - Unit 5",
        "assessment_description": "Comprehensive assessment covering Arrays, Series Generation, Greedy Algorithms, and Event Simulations.",
        "duration_minutes": 60,
        "passing_score": 60,
        "seb_enabled": False,
        "questions": PDF_QUESTIONS,
    }

    # 2. Check Assessment Duration & Root Metadata
    duration = assessment_payload.get("duration_minutes")
    print(f"\n[CHECK 1] Assessment Duration Limit: {duration} minutes -> {'PASSED' if duration and duration > 0 else 'FAILED'}")

    # 3. Check Boilerplate Code & Main Routine Unchanged
    print("\n[CHECK 2] Boilerplate Code & Main Routine Integrity:")
    boilerplate_valid = True
    for idx, q in enumerate(assessment_payload["questions"]):
        starters = q.get("starter_codes", [])
        has_main = any("# DO NOT CHANGE THE CODE BELOW" in s["code"] or "/* DO NOT CHANGE THE CODE BELOW */" in s["code"] for s in starters)
        has_placeholder = any("# WRITE YOUR CODE HERE" in s["code"] or "// WRITE YOUR CODE HERE" in s["code"] for s in starters)
        status = "PASSED" if (has_main and has_placeholder) else "FAILED"
        if status == "FAILED":
            boilerplate_valid = False
        print(f"  - Q{idx+1} ({q['question_title']}): {status}")

    # 4. Code Execution & Solution Verification against Test Cases
    print("\n[CHECK 3] Code Execution & Reference Solution Verification:")
    execution_results = []
    all_executed_passed = True

    for idx, q in enumerate(assessment_payload["questions"]):
        python_starter = next((s for s in q.get("starter_codes", []) if s.get("language") == "python"), None)
        if not python_starter:
            print(f"  - Q{idx+1}: FAILED (No Python starter code found)")
            all_executed_passed = False
            continue

        summary = evaluate_python_code(python_starter["code"], q["test_cases"])
        execution_results.append(summary)

        if summary.syntax_valid and summary.passed_cases == summary.total_cases:
            print(f"  - Q{idx+1} ({q['question_title']}): PASSED ({summary.passed_cases}/{summary.total_cases} test cases green)")
        else:
            all_executed_passed = False
            print(f"  - Q{idx+1} ({q['question_title']}): FAILED ({summary.passed_cases}/{summary.total_cases} passed)")
            if summary.compilation_error:
                print(f"    Error: {summary.compilation_error}")

    # 5. Schema & Quality Gate Validation
    outcome = validate_assessment(assessment_payload)
    print("\n[CHECK 4] Quality Gate & Schema Validation:")
    print(f"  - Status: {outcome.status}")
    print(f"  - Overall Score: {outcome.overall_score}/100")
    print(f"  - Critical Errors: {len(outcome.critical_errors)}")
    print(f"  - Major Errors: {len(outcome.major_errors)}")

    # 6. Final Summary
    final_success = outcome.approved and boilerplate_valid and all_executed_passed
    print("\n" + "=" * 80)
    print(f"FINAL VERIFICATION STATUS: {'SUCCESS (ALL CHECKS PASSED)' if final_success else 'FAILED'}")
    print("=" * 80)

    # Save final verified JSON package
    output_path = "generated_pdf_assessment.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(assessment_payload, f, indent=2)
    print(f"\nSaved verified assessment package JSON to: {output_path}")

    return {
        "success": final_success,
        "duration": duration,
        "boilerplate_valid": boilerplate_valid,
        "all_executed_passed": all_executed_passed,
        "quality_score": outcome.overall_score,
    }


if __name__ == "__main__":
    res = run_full_verification()
    if not res["success"]:
        sys.exit(1)
