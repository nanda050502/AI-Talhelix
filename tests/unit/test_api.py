"""Tests for the FastAPI layer."""

from __future__ import annotations

from fastapi.testclient import TestClient

from src.api.app import create_app
from src.providers import MockProvider
from tests.fixtures.assessment import sample_assessment


def _client():
    app = create_app()
    app.state.provider = MockProvider()
    return TestClient(app)


def test_health_endpoint() -> None:
    client = _client()
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["status"] == "ok"


def test_pipeline_status_endpoint() -> None:
    client = _client()
    resp = client.get("/api/v1/pipeline/status")
    assert resp.status_code == 200
    assert resp.json()["success"] is True


def test_validate_endpoint_approves_valid() -> None:
    client = _client()
    resp = client.post("/api/v1/validate", json={"assessment": sample_assessment()})
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["metadata"]["approved"] is True


def test_validate_endpoint_rejects_invalid() -> None:
    client = _client()
    data = sample_assessment()
    data["questions"] = []
    resp = client.post("/api/v1/validate", json={"assessment": data})
    body = resp.json()
    assert body["success"] is True
    assert body["metadata"]["approved"] is False


def test_validate_returns_error_envelope() -> None:
    client = _client()
    resp = client.post("/api/v1/validate", json={})
    assert resp.status_code == 422


def test_review_endpoint() -> None:
    client = _client()
    resp = client.post("/api/v1/review", json={"assessment": sample_assessment()})
    assert resp.status_code == 200
    assert resp.json()["success"] is True


def test_execute_endpoint_runs_real_code() -> None:
    client = _client()
    resp = client.post(
        "/api/v1/execute",
        json={
            "code": "import sys\nprint(sum(int(x) for x in sys.stdin.read().split()))\n",
            "language": "python",
            "test_cases": [
                {"input": "1 2 3", "expected_output": "6"},
                {"input": "10 20", "expected_output": "30"},
            ],
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    data = body["data"]
    assert data["status"] == "Accepted"
    assert data["passed_count"] == 2
    assert data["total_count"] == 2
    assert all(c["passed"] for c in data["cases"])
    assert data["cases"][0]["actual"] == "6"


def test_execute_endpoint_reports_wrong_answer_honestly() -> None:
    client = _client()
    resp = client.post(
        "/api/v1/execute",
        json={
            "code": "import sys\nprint('0')\n",
            "language": "python",
            "test_cases": [{"input": "1 2 3", "expected_output": "6"}],
        },
    )
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["status"] == "Wrong Answer"
    assert body["data"]["passed_count"] == 0
    assert body["data"]["cases"][0]["actual"] == "0"


def test_execute_endpoint_rejects_non_python() -> None:
    client = _client()
    resp = client.post(
        "/api/v1/execute",
        json={
            "code": "int main() { return 0; }",
            "language": "cpp",
            "test_cases": [],
        },
    )
    assert resp.status_code == 501
    assert resp.json()["success"] is False


def test_generate_assessment_endpoint() -> None:
    client = _client()
    resp = client.post(
        "/api/v1/generate-assessment",
        json={"request": "Create a Python assessment."},
        headers={"X-Request-ID": "req-abc"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["data"]["assessment"]["assessment_title"]
    assert body["requestId"] == "req-abc"


def test_generate_assessment_v2_endpoint() -> None:
    client = _client()
    resp = client.post(
        "/api/v1/generate-assessment/v2",
        json={"request": "Create a 2-question Python assessment on Sorting."},
        headers={"X-Request-ID": "req-v2"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["metadata"]["apiVersion"] == "v2"
    assert body["requestId"] == "req-v2"
    data = body["data"]
    assert data["assessment"]["assessment_title"]
    ep = data["engineering_package"]
    assert ep["referenceSolutions"]
    assert ep["hiddenTestCases"]
    assert ep["stressTestReports"]
    assert body["metadata"]["engineeringApproved"] is True


def test_generate_assessment_v2_accepts_stage_map() -> None:
    client = _client()
    resp = client.post(
        "/api/v1/generate-assessment/v2",
        json={
            "request": "Create a Python assessment on Trees.",
            "stage_map": {"intent": "mock", "questions": ["mock"]},
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    traces = body["data"]["engineering_package"]["traceability"]["stages"]
    assert all(t["provider"] == "mock" for t in traces)


def test_generate_assessment_v2_graph_orchestrator() -> None:
    client = _client()
    resp = client.post(
        "/api/v1/generate-assessment/v2",
        json={
            "request": "Create a 1-question Python assessment on Stacks.",
            "orchestrator": "graph",
            "stage_map": {"intent": "mock", "questions": ["mock"]},
        },
    )
    assert resp.status_code == 200, resp.json()
    body = resp.json()
    assert body["success"] is True
    assert body["metadata"]["orchestrator"] == "graph"
    ep = body["data"]["engineering_package"]
    assert ep["referenceSolutions"]
    assert ep["hiddenTestCases"]
    assert ep["stressTestReports"]
    assert body["metadata"]["engineeringApproved"] is True


def test_validate_v2_endpoint() -> None:
    client = _client()
    pipeline_data = None
    resp = client.post(
        "/api/v1/generate-assessment/v2",
        json={"request": "Create a Python assessment on Graphs."},
    )
    pipeline_data = resp.json()["data"]["engineering_package"]
    resp2 = client.post("/api/v1/validate/v2", json={"assessment": pipeline_data})
    assert resp2.status_code == 200
    body2 = resp2.json()
    assert body2["success"] is True
    assert body2["metadata"]["engineeringApproved"] is True
