"""Sample valid assessment used across tests."""

from copy import deepcopy

VALID_ASSESSMENT = {
    "assessment_title": "Array Mastery for Freshers",
    "assessment_description": "A focused assessment on array manipulation fundamentals.",
    "duration_minutes": 60,
    "passing_score": 60,
    "seb_enabled": False,
    "questions": [
        {
            "question_title": "Two Sum",
            "question_difficulty": "easy",
            "question_marks": 10,
            "question_tags": ["arrays", "hashing"],
            "description": (
                "Given an array of integers, return indices of two numbers that add to a target."
            ),
            "input_format": "An integer array and a target.",
            "output_format": "Two indices separated by a space.",
            "constraints": ["1 <= n <= 10^5", "-10^9 <= arr[i] <= 10^9"],
            "examples": [
                {"input": "3 6", "expected_output": "0 1", "explanation": "Two numbers sum to 6."}
            ],
            "starter_codes": [
                {
                    "language": "python",
                    "code": "def two_sum(arr, target):\n    WRITE_YOUR_CODE_HERE",
                }
            ],
            "test_cases": [
                {
                    "input": "3 6",
                    "expected_output": "0 1",
                    "explanation": "Sample case.",
                    "is_sample": True,
                    "order_index": 0,
                    "weight": 1,
                }
            ],
            "time_limit_ms": 2000,
            "memory_limit_kb": 262144,
            "max_submissions": 10,
        }
    ],
}


def sample_assessment() -> dict:
    """Return a deep copy of the valid assessment fixture."""
    return deepcopy(VALID_ASSESSMENT)
