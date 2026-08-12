"""Real websearch researcher for LeetCode problems.

The "websearch" role in the assessment pipeline resolves a referenced problem
(by LeetCode id, title slug, or title words) into a faithful, canonical
profile using LeetCode's public GraphQL API. It is the live counterpart to the
curated offline library (``src.engineering.problems``) and is consulted first
by the research stage: if the user references a real problem, the profile —
statement, examples, constraints, difficulty, topic tags, function signature,
and per-language starter snippets — is grounded in the actual problem rather
than generic concept content.

No problem statement is ever copied verbatim into the assessment; the fetched
data grounds an original, faithful question plus its boilerplate and tests.
"""

from __future__ import annotations

import json
import re
import threading
import time
from html import unescape
from typing import Any

import requests

GRAPHQL_URL = "https://leetcode.com/graphql"
PROBLEMS_ALL_URL = "https://leetcode.com/api/problems/all/"
REQUEST_TIMEOUT = 15.0

_HTTP = requests.Session()
_PROBLEMS_LOCK = threading.Lock()
_PROBLEMS_INDEX: list[dict[str, Any]] | None = None
_PROBLEMS_FETCHED_AT = 0.0
_PROBLEMS_TTL = 6 * 60 * 60

_SNIPPET_LANG = {
    "python3": "python",
    "python": "python",
    "java": "java",
    "c++": "cpp",
    "cpp": "cpp",
    "javascript": "javascript",
    "typescript": "typescript",
}

_TAG_ALGORITHM: dict[str, str] = {
    "Array": "Iterative scan",
    "Hash Table": "Hash table lookup",
    "Hash Table/Array": "Hash table lookup",
    "Two Pointers": "Two pointers",
    "Sliding Window": "Sliding window",
    "Binary Search": "Binary search",
    "Sorting": "Comparison sort",
    "Dynamic Programming": "Dynamic programming",
    "Greedy": "Greedy algorithm",
    "Backtracking": "Backtracking",
    "Depth-First Search": "Depth-First Search",
    "Breadth-First Search": "Breadth-First Search",
    "Tree": "Tree traversal",
    "Binary Tree": "Binary tree traversal",
    "Graph": "Graph traversal",
    "Recursion": "Recursion",
    "Stack": "Stack-based processing",
    "Queue": "Queue-based processing",
    "Heap (Priority Queue)": "Heap / priority queue",
    "Linked List": "Linked list traversal",
    "Math": "Mathematical derivation",
    "String": "String scanning",
    "Matrix": "Matrix traversal",
    "Trie": "Trie lookup",
    "Union Find": "Union-find (DSU)",
    "Divide and Conquer": "Divide and conquer",
    "Bit Manipulation": "Bit manipulation",
    "Monotonic Stack": "Monotonic stack",
    "Prefix Sum": "Prefix sums",
    "Topological Sort": "Topological sort",
    "Shortest Path": "Dijkstra / BFS shortest path",
    "Memoization": "Memoized recursion",
}

_TAG_COMPLEXITY: dict[str, str] = {
    "Array": "O(N)",
    "Hash Table": "O(N) average",
    "Two Pointers": "O(N)",
    "Sliding Window": "O(N)",
    "Binary Search": "O(log N)",
    "Sorting": "O(N log N)",
    "Dynamic Programming": "O(N * K)",
    "Greedy": "O(N log N)",
    "Backtracking": "exponential worst case",
    "Depth-First Search": "O(N)",
    "Breadth-First Search": "O(N)",
    "Tree": "O(N)",
    "Binary Tree": "O(N)",
    "Graph": "O(V + E)",
    "Recursion": "exponential worst case",
    "Stack": "O(N)",
    "Queue": "O(N)",
    "Heap (Priority Queue)": "O(N log N)",
    "Linked List": "O(N)",
    "Math": "O(log N)",
    "String": "O(N)",
    "Matrix": "O(R * C)",
    "Trie": "O(N * L)",
    "Union Find": "O(N alpha(N))",
    "Divide and Conquer": "O(N log N)",
    "Bit Manipulation": "O(N)",
    "Monotonic Stack": "O(N)",
    "Prefix Sum": "O(N)",
    "Topological Sort": "O(V + E)",
    "Shortest Path": "O((V + E) log V)",
    "Memoization": "O(N)",
}


def _load_index() -> list[dict[str, Any]]:
    """Return the cached (TTL-bounded) LeetCode problem index, fetching on miss."""
    global _PROBLEMS_INDEX, _PROBLEMS_FETCHED_AT
    now = time.time()
    if _PROBLEMS_INDEX is None or now - _PROBLEMS_FETCHED_AT > _PROBLEMS_TTL:
        try:
            resp = _HTTP.get(PROBLEMS_ALL_URL, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
            _PROBLEMS_INDEX = data.get("stat_status_pairs") or []
            _PROBLEMS_FETCHED_AT = now
        except Exception:
            _PROBLEMS_INDEX = _PROBLEMS_INDEX or []
    return _PROBLEMS_INDEX or []


def fetch_problem_by_slug(slug: str) -> dict[str, Any] | None:
    """Fetch the full problem payload for a title slug from LeetCode."""
    query = """
    query questionData($titleSlug: String!) {
      question(titleSlug: $titleSlug) {
        questionId
        title
        titleSlug
        difficulty
        isPaidOnly
        content
        metaData
        topicTags { name slug }
        exampleTestcases
        hints
        codeSnippets { lang langSlug code }
      }
    }
    """
    try:
        resp = _HTTP.post(
            GRAPHQL_URL,
            json={"query": query, "variables": {"titleSlug": slug}},
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
        question = (resp.json().get("data") or {}).get("question")
        if not question or question.get("isPaidOnly"):
            return None
        return question
    except Exception:
        return None


def resolve_slug(request: str) -> str | None:
    """Map a natural-language request to a LeetCode title slug (or None)."""
    lowered = request.lower()

    id_match = re.search(
        r"(?:leetcode|lc|problem|task|item|#)\s*#?\s*(\d{1,5})(?!\d)",
        lowered,
    )
    if id_match:
        target_id = int(id_match.group(1))
        pairs = _load_index()
        for pair in pairs:
            stat = pair.get("stat") or {}
            if int(stat.get("frontend_question_id") or -1) == target_id:
                slug = stat.get("question__title_slug")
                if slug:
                    return slug
        return None

    slug_m = re.search(r"(?:leetcode\.com/problems/|/problems/)([a-z0-9-]+)", lowered)
    if slug_m:
        return slug_m.group(1)

    pairs = _load_index()

    candidate = re.sub(r"[^a-z0-9]+", "-", lowered).strip("-")
    for pair in pairs:
        stat = pair.get("stat") or {}
        title = (stat.get("question__title") or "").lower()
        slug = stat.get("question__title_slug") or ""
        if candidate and (candidate == slug or candidate in slug or slug in candidate):
            return slug
        if title and _title_matches(title, lowered):
            return slug

    tokens = {t for t in re.split(r"[^a-z0-9]+", lowered) if len(t) >= 3}
    if not tokens:
        return None
    best: tuple[int, str | None] = (0, None)
    for pair in pairs:
        stat = pair.get("stat") or {}
        title = (stat.get("question__title") or "").lower()
        slug = stat.get("question__title_slug") or ""
        title_tokens = {t for t in re.split(r"[^a-z0-9]+", title) if len(t) >= 3}
        overlap = len(tokens & title_tokens)
        if overlap > best[0]:
            best = (overlap, slug)
    return best[1] if best[0] >= 2 else None


def _title_matches(title: str, lowered_request: str) -> bool:
    """True when the request contains the whole problem title (word-bounded)."""
    title_compact = re.sub(r"[^a-z0-9]+", "", title)
    if not title_compact or len(title_compact) < 4:
        return False
    return title_compact in re.sub(r"[^a-z0-9]+", "", lowered_request)


def build_profile(question: dict[str, Any]) -> dict[str, Any] | None:
    """Convert a raw GraphQL question payload into the canonical profile dict."""
    content = question.get("content") or ""
    description, constraints = _parse_content(content)
    examples = _parse_examples(content, question.get("metaData") or "{}")
    topics = [(t.get("name") or "") for t in (question.get("topicTags") or [])]
    topics = [t for t in topics if t]
    algorithm = _infer_algorithm(topics)
    complexity = _infer_complexity(topics)
    snippets = [
        {
            "language": _SNIPPET_LANG.get(s.get("langSlug") or s.get("lang") or "", ""),
            "lang": s.get("lang", ""),
            "code": s.get("code", ""),
        }
        for s in (question.get("codeSnippets") or [])
        if _SNIPPET_LANG.get(s.get("langSlug") or s.get("lang") or "")
    ]

    return {
        "id": str(question.get("questionId", "")),
        "slug": question.get("titleSlug", ""),
        "title": f"{question.get('title', '')} (LeetCode {question.get('questionId', '')})",
        "topics": topics or ["Algorithms"],
        "difficulty": str(question.get("difficulty", "MEDIUM")).upper(),
        "description": description or "Problem statement from the referenced LeetCode problem.",
        "input_format": _describe_input(question.get("metaData") or "{}"),
        "output_format": _describe_output(question.get("metaData") or "{}"),
        "constraints": constraints or ["Constraints from the referenced problem."],
        "examples": examples,
        "algorithm": algorithm,
        "complexity": complexity,
        "reference": "",
        "test_inputs": [
            (ex["input"], f"sample case {idx + 1}")
            for idx, ex in enumerate(examples)
        ],
        "code_snippets": snippets,
        "hints": list(question.get("hints") or []),
    }


def from_request(request: str) -> dict[str, Any] | None:
    """Resolve and fetch a referenced LeetCode problem into a profile."""
    slug = resolve_slug(request)
    if not slug:
        return None
    question = fetch_problem_by_slug(slug)
    if not question:
        return None
    return build_profile(question)


def _strip_html(value: str) -> str:
    value = re.sub(r"<sup>(.*?)</sup>", r"^\1", value, flags=re.DOTALL | re.IGNORECASE)
    value = re.sub(r"<sub>(.*?)</sub>", r"_\1", value, flags=re.DOTALL | re.IGNORECASE)
    value = re.sub(r"<[^>]+>", " ", value)
    value = unescape(value)
    return value.replace("\u00a0", " ").replace("\u200b", "")


def _parse_content(content: str) -> tuple[str, list[str]]:
    """Return (description_without_examples, constraints) from the HTML content."""
    constraints: list[str] = []
    cons_match = re.search(
        r"<strong>\s*Constraints:\s*</strong>\s*</p>\s*(<ul>.*?</ul>)",
        content,
        re.DOTALL | re.IGNORECASE,
    )
    if cons_match:
        for item in re.findall(r"<li>(.*?)</li>", cons_match.group(1), re.DOTALL):
            clean = _strip_html(item).strip()
            if clean:
                constraints.append(clean)
        content = content.replace(cons_match.group(0), "")

    examples_match = re.search(r"<strong\s+class=\"example\".*?</pre>", content, re.DOTALL)
    while examples_match:
        content = content.replace(examples_match.group(0), "")
        examples_match = re.search(
            r"<strong\s+class=\"example\".*?</pre>", content, re.DOTALL
        )

    description = _strip_html(content)
    description = re.sub(r"\n[ \t]*\n\s*\n+", "\n\n", description)
    description = re.sub(r"[ \t]+\n", "\n", description)
    description = re.sub(r"\n{3,}", "\n\n", description).strip()
    description = re.sub(r"^.*?\bConstraints:\s*", "", description).strip()
    return description, constraints


def _parse_examples(content: str, meta_data: str) -> list[dict[str, Any]]:
    """Parse Example blocks from the HTML content into stdin/stdout cases.

    LeetCode examples are function-call shaped (``nums = [2,7,11,15]``). Each
    block is converted to a self-contained stdin contract: one argument per
    line (serialized), with the return value serialized as the expected output.
    """
    try:
        meta = json.loads(meta_data)
    except (json.JSONDecodeError, TypeError):
        meta = {}
    params = meta.get("params") or []
    return_type = (meta.get("return") or {}).get("type", "")

    blocks = re.findall(
        r"<strong\s+class=\"example\">\s*Example \d+:\s*</strong>\s*<pre>(.*?)</pre>",
        content,
        re.DOTALL | re.IGNORECASE,
    )
    if not blocks:
        blocks = re.findall(r"<pre>(.*?)</pre>", content, re.DOTALL)

    examples: list[dict[str, Any]] = []
    for block in blocks:
        text = unescape(re.sub(r"<[^>]+>", "", block))
        text = text.replace("\u00a0", " ").strip()
        input_lines: list[str] = []
        output = ""
        explanation = ""
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if line.lower().startswith(("input:", "output:", "explanation:")):
                label, _, rest = line.partition(":")
                rest = rest.strip()
                label_lower = label.lower()
                if label_lower == "input":
                    input_lines.append(rest)
                elif label_lower == "output":
                    output = rest
                elif label_lower == "explanation":
                    explanation = rest
            elif line.lower() == "input":
                continue
            elif line.lower() == "output":
                continue
            elif line.lower() == "explanation":
                continue
            elif input_lines and not output:
                if line.lower().startswith("output") and ":" not in line:
                    continue
                if line.lower().startswith("explanation") and ":" not in line:
                    continue
                input_lines.append(line)

        if not input_lines:
            continue
        if params and len(input_lines) == 1:
            serialized = _split_param_line(input_lines[0], params)
            if serialized is not None:
                input_lines = serialized
        stdin_input = "\n".join(input_lines)
        examples.append(
            {
                "input": stdin_input,
                "output": output,
                "explanation": explanation or "Sample case.",
            }
        )
    return examples


def _split_param_line(line: str, params: list[dict[str, Any]]) -> list[str] | None:
    """Best-effort split of a single example line into one line per param."""
    if len(params) <= 1:
        return None
    pieces: list[str] = []
    start = 0
    for j, p in enumerate(params):
        name = p.get("name") or ""
        marker = f"{name} ="
        m_pos = line.lower().find(marker, start)
        if m_pos == -1:
            return None
        piece_end = len(line)
        for k in range(j + 1, len(params)):
            k_pos = line.lower().find(f"{params[k].get('name', '')} =", m_pos + 1)
            if k_pos != -1:
                piece_end = min(piece_end, k_pos)
        piece = line[m_pos:piece_end].strip()
        piece = re.sub(r",\s*$", "", piece)
        pieces.append(piece)
        start = piece_end
    return pieces if len(pieces) == len(params) else None


def _describe_input(meta_data: str) -> str:
    try:
        meta = json.loads(meta_data)
    except (json.JSONDecodeError, TypeError):
        meta = {}
    params = meta.get("params") or []
    if not params:
        return "Standard input."
    lines = ["Function arguments, provided in order, one per line:"]
    for p in params:
        lines.append(f"- {p.get('name', 'arg')} ({p.get('type', 'value')})")
    return "\n".join(lines)


def _describe_output(meta_data: str) -> str:
    try:
        meta = json.loads(meta_data)
    except (json.JSONDecodeError, TypeError):
        meta = {}
    return_type = (meta.get("return") or {}).get("type", "")
    return f"The function's return value ({return_type or 'value'}), serialized to stdout."


def _infer_algorithm(topics: list[str]) -> str:
    for topic in topics:
        if topic in _TAG_ALGORITHM:
            return _TAG_ALGORITHM[topic]
    return "Iterative scan"


def _infer_complexity(topics: list[str]) -> str:
    for topic in topics:
        if topic in _TAG_COMPLEXITY:
            return _TAG_COMPLEXITY[topic]
    return "O(N)"


__all__ = [
    "build_profile",
    "fetch_problem_by_slug",
    "from_request",
    "resolve_slug",
]
