"""Live Pipeline Evaluation Suite.

Generates a fresh assessment from a multi-parameter sample prompt, runs the full
pipeline execution, evaluates generated artifacts, and produces an end-to-end audit.
"""

from __future__ import annotations

import json
from src.orchestrator import GenerationPipeline
from src.prompts import PromptRegistry
from src.providers import MockProvider
from src.validators import evaluate_python_code, validate_assessment


def run_pipeline_evaluation():
    print("=" * 80)
    print("AI TALHELIX — AUTOMATED PIPELINE EVALUATION SUITE")
    print("=" * 80)

    # 1. Sample Input Request
    sample_input_prompt = (
        "Create a 3-question coding assessment for Senior Backend Developers focusing on "
        "Data Structures & Algorithms. Include 1 Easy question on Hash Tables, 1 Medium "
        "question on Binary Search, and 1 Hard question on Dynamic Programming. "
        "Enable lockdown browser mode, set duration to 90 minutes, and target a passing score of 75%."
    )

    print(f"\n[SAMPLE INPUT PROMPT]\n\"{sample_input_prompt}\"\n")

    # 2. Run Pipeline
    registry = PromptRegistry("context/prompts")
    registry.discover()
    pipeline = GenerationPipeline(provider=MockProvider(), registry=registry)

    result = pipeline.generate(sample_input_prompt, request_id="eval-req-001")
    package = result.package
    val_report = result.validation

    # 3. Evaluate Metric 1: Intent Parameter Extraction
    duration = package.get("duration_minutes")
    passing = package.get("passing_score")
    title = package.get("assessment_title")
    questions = package.get("questions", [])

    print("-" * 80)
    print("EVALUATION MATRIX & METRICS:")
    print("-" * 80)

    print("\n1. PARAMETER & METADATA EXTRACTION:")
    print(f"   • Assessment Title  : {title}")
    print(f"   • Duration Limit    : {duration} mins (Target: 90 mins) -> {'PASS' if duration == 90 else 'FALLBACK (60)'}")
    print(f"   • Passing Score     : {passing}% (Target: 75%) -> {'PASS' if passing == 75 else 'FALLBACK (70)'}")
    print(f"   • Total Questions   : {len(questions)} (Target: 3) -> {'PASS' if len(questions) == 3 else 'FAIL'}")

    # 4. Evaluate Metric 2: Question Blueprint & Progression
    print("\n2. QUESTION BLUEPRINT & PROGRESSION:")
    for idx, q in enumerate(questions):
        q_title = q.get("question_title")
        q_diff = q.get("question_difficulty")
        q_marks = q.get("question_marks")
        q_tags = q.get("question_tags", [])
        print(f"   • Question {idx+1}: '{q_title}' | Difficulty: {q_diff} | Marks: {q_marks} | Tags: {q_tags[:3]}")

    # 5. Evaluate Metric 3: Boilerplate Code Integrity
    print("\n3. BOILERPLATE CODE INTEGRITY:")
    all_starter_valid = True
    for idx, q in enumerate(questions):
        starters = q.get("starter_codes", [])
        langs = [s.get("language") for s in starters]
        has_main = any("# DO NOT CHANGE THE CODE BELOW" in s.get("code", "") or "DO NOT CHANGE" in s.get("code", "") for s in starters)
        print(f"   • Question {idx+1}: Languages: {langs} | Driver Harness: {'PRESENT' if has_main else 'MISSING'}")
        if not has_main:
            all_starter_valid = False

    # 6. Evaluate Metric 4: Test Suite Completeness & Weight Allocation
    print("\n4. TEST SUITE & WEIGHT DISTRIBUTION:")
    all_test_valid = True
    for idx, q in enumerate(questions):
        tcs = q.get("test_cases", [])
        sample_count = sum(1 for tc in tcs if tc.get("is_sample"))
        hidden_count = sum(1 for tc in tcs if not tc.get("is_sample"))
        total_weight = sum(tc.get("weight", 0) for tc in tcs)
        print(f"   • Question {idx+1}: Total Cases: {len(tcs)} (Sample: {sample_count}, Hidden: {hidden_count}) | Weight Sum: {total_weight}%")
        if len(tcs) < 2 or total_weight <= 0:
            all_test_valid = False

    # 7. Evaluate Metric 5: Code Execution Sandbox Evaluation
    print("\n5. SANDBOX CODE EXECUTION TEST:")
    all_exec_valid = True
    for idx, q in enumerate(questions):
        python_starter = next((s for s in q.get("starter_codes", []) if s.get("language") == "python"), None)
        if python_starter:
            exec_summary = evaluate_python_code(python_starter["code"], q.get("test_cases", []))
            print(f"   • Question {idx+1}: Syntax Valid: {exec_summary.syntax_valid} | Executable: {exec_summary.executable}")
            if not exec_summary.syntax_valid:
                all_exec_valid = False

    # 8. Evaluate Metric 6: Quality Gate Score
    score = val_report.get("overall_score", 0)
    status = val_report.get("status", "REJECTED")
    print(f"\n6. QUALITY GATE SCORE & APPROVAL:")
    print(f"   • Overall Quality Score : {score}/100")
    print(f"   • Approval Status       : {status}")
    print(f"   • Critical Errors       : {len(val_report.get('critical_errors', []))}")
    print(f"   • Major Errors          : {len(val_report.get('major_errors', []))}")

    # 9. Final Score Calculation
    print("\n" + "=" * 80)
    final_pass = result.success and len(questions) == 3 and score >= 95.0
    print(f"OVERALL PIPELINE EVALUATION: {'PASSED (SCORE: ' + str(score) + '/100)' if final_pass else 'FAILED'}")
    print("=" * 80)

    # Save output JSON
    output_filename = "eval_output_assessment.json"
    with open(output_filename, "w", encoding="utf-8") as f:
        json.dump(package, f, indent=2)
    print(f"\nSaved evaluation output JSON to: {output_filename}")


if __name__ == "__main__":
    run_pipeline_evaluation()
