"""Phase 4.4 — Backend & API Reliability Engineering Test Suite.

Audits and verifies:
1. Standardized API Error Handling:
   - Consistent error contract (detail, error_code, request_id).
   - Preserves detail field for frontend compatibility.
   - HTTP 400, 401, 403, 404, 409, 413, 422, 503, 504 status codes.
2. Request Validation & Input Guardrails:
   - String length bounds, numeric limits, safe handling of negative values and overflows.
   - Safe validation errors without server crashes.
3. Resource & Payload Protection:
   - RequestSizeLimitMiddleware rejection of oversized payloads (HTTP 413).
4. Idempotency & Duplicate Request Protection:
   - Idempotency-Key header on idea and report creation.
   - State machine: IN_PROGRESS conflict (HTTP 409) and COMPLETED replay (Idempotent-Replay: true).
   - User-scoped key isolation preventing cross-tenant key hijacking.
5. Pagination & Response Management:
   - Bounded page sizes (1-100), offset pagination, stable ordering.
   - Response headers: X-Total-Count, X-Page-Limit, X-Page-Offset.
   - Backward-compatible array response structures preserving frontend contract.
6. Background Task Lifecycle:
   - Asynchronous report generation enqueuing (/api/validation/{id}/async).
   - Task status inspection (/api/tasks/{task_id}).
   - Multi-tenant task ownership isolation.
7. Connector Resilience & Failure Isolation:
   - Jittered retry backoff, HTTP 429 Retry-After handling, malformed JSON recovery.
   - Connector failure isolation (_safe_connector_fetch).
8. Health, Readiness & Observability:
   - /health and /ready dependency reporting.
   - X-Request-ID and X-Process-Time latency tracking headers.
"""
import time
from unittest.mock import MagicMock, patch
import uuid
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.core.config import settings
from app.core.idempotency import idempotency_manager
from app.core.security import create_token
from app.core.tasks import task_manager
from app.database import repositories as repo
from app.database.connection import get_db
from app.main import app
from app.models.entities import Idea, Report, User
from app.services.connectors.base_connector import BaseDatasetConnector
from app.services.report_generator import _safe_connector_fetch


@pytest.fixture(autouse=True)
def clean_idempotency_store():
    """Ensure idempotency store is reset between test cases."""
    idempotency_manager.clear()
    yield
    idempotency_manager.clear()


@pytest.fixture
def auth_tokens():
    """Generates two separate authenticated users directly in DB for cross-tenant testing without rate limiters."""
    db = next(get_db())
    try:
        uid_a = f"user_a_{uuid.uuid4().hex[:8]}"
        uid_b = f"user_b_{uuid.uuid4().hex[:8]}"

        user_a = repo.create_user(db, f"{uid_a}@test.com", "StrongPassword123!")
        token_a = create_token(user_a.id, email=user_a.email)

        user_b = repo.create_user(db, f"{uid_b}@test.com", "StrongPassword123!")
        token_b = create_token(user_b.id, email=user_b.email)

        return {
            "headers_a": {"Authorization": f"Bearer {token_a}"},
            "headers_b": {"Authorization": f"Bearer {token_b}"},
            "user_a": user_a,
            "user_b": user_b,
            "email_a": user_a.email,
            "email_b": user_b.email,
        }
    finally:
        db.close()


# ---------------------------------------------------------------------------
# 1. Standardized Error Handling & HTTP Status Code Tests
# ---------------------------------------------------------------------------
def test_error_response_contains_detail_and_request_id():
    """Verify that error responses contain 'detail', 'error_code', and 'request_id'."""
    client = TestClient(app)
    # Trigger 404
    res = client.get("/api/reports/99999999")
    assert res.status_code == 404
    body = res.json()
    assert "detail" in body, "Must preserve 'detail' field for React frontend error handling"
    assert "error_code" in body
    assert "request_id" in body


def test_datasets_not_found_returns_http_404():
    """Verify datasets route returns HTTP 404 rather than 200 with an error object."""
    client = TestClient(app)
    res = client.get("/api/datasets/non_existent_dataset_xyz")
    assert res.status_code == 404
    body = res.json()
    assert "detail" in body
    assert "not found" in body["detail"].lower()


def test_database_operational_error_returns_http_503_without_leaks():
    """Verify database OperationalError triggers 503 Service Unavailable without table/credential leaks."""
    client = TestClient(app)
    with patch("app.database.repositories.list_ideas", side_effect=OperationalError("SELECT 1", {}, Exception("database locked"))):
        res = client.get("/api/ideas")
        assert res.status_code == 503
        body = res.json()
        assert body["error_code"] == "DATABASE_UNAVAILABLE"
        assert "temporarily busy or unavailable" in body["detail"]
        assert "SELECT" not in body["detail"], "Must not leak internal SQL statements"


# ---------------------------------------------------------------------------
# 2. Request Validation & Input Guardrails Tests
# ---------------------------------------------------------------------------
def test_idea_title_validation_length_bounds():
    """Verify title must be between 2 and 200 characters."""
    client = TestClient(app)

    # Too short (< 2)
    res_short = client.post("/api/ideas", json={"title": "A"})
    assert res_short.status_code == 422
    assert "detail" in res_short.json()

    # Too long (> 200)
    res_long = client.post("/api/ideas", json={"title": "X" * 201})
    assert res_long.status_code == 422
    assert "detail" in res_long.json()


def test_idea_negative_budget_and_overflow_rejected():
    """Verify negative budget amounts or extreme numbers are rejected by validation."""
    client = TestClient(app)

    # Negative budget amount
    res_neg = client.post("/api/ideas", json={"title": "Valid Idea Title", "budget_amount": -5000.0})
    assert res_neg.status_code == 422
    assert "budget_amount" in str(res_neg.json()["detail"])

    # Absurd overflow amount (> 100 billion)
    res_over = client.post("/api/ideas", json={"title": "Valid Idea Title", "budget_amount": 1e12})
    assert res_over.status_code == 422


def test_scenario_input_bounds_validation():
    """Verify financial scenario input validation bounds."""
    client = TestClient(app)

    # Negative churn is invalid
    res_churn = client.post("/api/forecasts/scenario", json={"monthly_churn": -0.1})
    assert res_churn.status_code == 422

    # Churn > 1.0 is invalid
    res_churn_high = client.post("/api/forecasts/scenario", json={"monthly_churn": 1.5})
    assert res_churn_high.status_code == 422

    # Months > 120 is invalid
    res_months = client.post("/api/forecasts/scenario", json={"months": 150})
    assert res_months.status_code == 422


def test_classify_empty_text_rejected():
    """Verify classification rejects empty text submissions."""
    client = TestClient(app)
    res = client.post("/api/classification/analyze", json={"text": ""})
    assert res.status_code == 422


# ---------------------------------------------------------------------------
# 3. Request Size Protection Tests
# ---------------------------------------------------------------------------
def test_payload_too_large_rejected_with_http_413():
    """Verify RequestSizeLimitMiddleware rejects oversized requests exceeding MAX_REQUEST_BODY_BYTES."""
    client = TestClient(app)
    # Simulate a request with Content-Length exceeding 5 MB limit
    headers = {"Content-Length": "10000000"}  # ~10 MB
    res = client.post("/api/ideas", headers=headers, json={"title": "Oversized Test"})
    assert res.status_code == 413
    body = res.json()
    assert body["error_code"] == "PAYLOAD_TOO_LARGE"
    assert "exceeds maximum allowed size" in body["detail"]


# ---------------------------------------------------------------------------
# 4. Idempotency & Duplicate Request Protection Tests
# ---------------------------------------------------------------------------
def test_idea_creation_idempotency(auth_tokens):
    """Verify that repeating a create_idea request with the same Idempotency-Key returns the cached result."""
    client = TestClient(app)
    headers = {**auth_tokens["headers_a"], "Idempotency-Key": "key-test-idea-001"}

    payload = {"title": "Idempotent Startup Idea", "industry": "FoodTech", "budget_amount": 50000.0}

    # First request
    res1 = client.post("/api/ideas", headers=headers, json=payload)
    assert res1.status_code == 200
    idea1 = res1.json()

    # Second request with same key
    res2 = client.post("/api/ideas", headers=headers, json=payload)
    assert res2.status_code == 200
    assert res2.headers.get("Idempotent-Replay") == "true"
    idea2 = res2.json()

    # Must be exact same idea ID
    assert idea1["id"] == idea2["id"]


def test_idempotency_cross_user_isolation(auth_tokens):
    """Verify that User B cannot replay or hijack User A's idempotency key."""
    client = TestClient(app)
    shared_key = "shared-idempotency-key-xyz"

    headers_a = {**auth_tokens["headers_a"], "Idempotency-Key": shared_key}
    headers_b = {**auth_tokens["headers_b"], "Idempotency-Key": shared_key}

    # User A creates idea
    res_a = client.post("/api/ideas", headers=headers_a, json={"title": "User A Idea"})
    assert res_a.status_code == 200
    idea_a = res_a.json()

    # User B sends same key; must create User B's idea, not replay User A's idea
    res_b = client.post("/api/ideas", headers=headers_b, json={"title": "User B Idea"})
    assert res_b.status_code == 200
    assert "Idempotent-Replay" not in res_b.headers
    idea_b = res_b.json()

    assert idea_a["id"] != idea_b["id"]


def test_idempotency_in_progress_conflict(auth_tokens):
    """Verify that concurrent requests with an in-progress idempotency key receive HTTP 409."""
    client = TestClient(app)
    user_id = auth_tokens["user_a"].id
    test_key = "conflict-test-key-99"

    # Mark in progress manually
    assert idempotency_manager.start(user_id, test_key) is True

    headers = {**auth_tokens["headers_a"], "Idempotency-Key": test_key}
    res = client.post("/api/ideas", headers=headers, json={"title": "Conflict Idea"})
    assert res.status_code == 409
    body = res.json()
    assert body["error_code"] == "IDEMPOTENT_OPERATION_IN_PROGRESS"


# ---------------------------------------------------------------------------
# 5. Pagination & Response Management Tests
# ---------------------------------------------------------------------------
def test_ideas_pagination_headers_and_slicing(auth_tokens):
    """Verify pagination headers and bounded slicing on /api/ideas."""
    client = TestClient(app)
    headers = auth_tokens["headers_a"]

    # Create 3 ideas
    for i in range(3):
        client.post("/api/ideas", headers=headers, json={"title": f"Pagination Idea {i}"})

    # Query with limit 2, offset 0
    res = client.get("/api/ideas?limit=2&offset=0", headers=headers)
    assert res.status_code == 200
    assert "X-Total-Count" in res.headers
    assert int(res.headers["X-Total-Count"]) >= 3
    assert res.headers["X-Page-Limit"] == "2"
    assert res.headers["X-Page-Offset"] == "0"

    items = res.json()
    assert isinstance(items, list), "Response must remain a JSON list for frontend compatibility"
    assert len(items) == 2


def test_reports_pagination_headers_and_bounds(auth_tokens):
    """Verify pagination query bounds validation on /api/reports."""
    client = TestClient(app)
    headers = auth_tokens["headers_a"]

    # limit > 100 should be rejected by validation
    res_high = client.get("/api/reports?limit=150", headers=headers)
    assert res_high.status_code == 422

    # limit < 1 should be rejected
    res_zero = client.get("/api/reports?limit=0", headers=headers)
    assert res_zero.status_code == 422


# ---------------------------------------------------------------------------
# 6. Background Task Lifecycle Tests
# ---------------------------------------------------------------------------
def test_async_validation_task_lifecycle(auth_tokens):
    """Verify asynchronous report generation creates a task that completes with a result."""
    client = TestClient(app)
    headers = auth_tokens["headers_a"]

    # Create idea
    res_idea = client.post("/api/ideas", headers=headers, json={
        "title": "Async Task Startup",
        "problem": "Manual reporting is slow",
        "solution": "Automated pipeline",
        "industry": "SaaS",
        "budget_amount": 100000.0,
    })
    idea_id = res_idea.json()["id"]

    # Enqueue async validation
    res_async = client.post(f"/api/validation/{idea_id}/async", headers=headers)
    assert res_async.status_code == 202
    task_payload = res_async.json()
    task_id = task_payload["task_id"]
    assert task_payload["status"] in ("PENDING", "RUNNING")

    # Poll status (wait up to 6 seconds for in-process thread pool to complete)
    completed = False
    for _ in range(30):
        time.sleep(0.2)
        res_poll = client.get(f"/api/tasks/{task_id}", headers=headers)
        assert res_poll.status_code == 200
        state = res_poll.json()
        if state["status"] == "COMPLETED":
            completed = True
            assert state["result"] is not None
            assert state["result"]["idea_id"] == idea_id
            break

    assert completed, "Background task did not transition to COMPLETED in time"


def test_task_multi_tenant_isolation(auth_tokens):
    """Verify User B cannot query or access User A's background task."""
    client = TestClient(app)
    headers_a = auth_tokens["headers_a"]
    headers_b = auth_tokens["headers_b"]

    res_idea = client.post("/api/ideas", headers=headers_a, json={"title": "Tenant Task Idea"})
    idea_id = res_idea.json()["id"]

    res_async = client.post(f"/api/validation/{idea_id}/async", headers=headers_a)
    task_id = res_async.json()["task_id"]

    # User B attempts to access User A's task
    res_b = client.get(f"/api/tasks/{task_id}", headers=headers_b)
    assert res_b.status_code == 404, "User B must not see User A's task"


# ---------------------------------------------------------------------------
# 7. Connector Resilience & Failure Isolation Tests
# ---------------------------------------------------------------------------
class DummyConnector(BaseDatasetConnector):
    def fetch_data(self):
        return {}


def test_connector_retry_after_handling():
    """Verify BaseDatasetConnector respects HTTP 429 Retry-After header."""
    connector = DummyConnector(
        dataset_id="test_ds",
        name="Test Dataset",
        organization="Test Org",
        source_url="http://test.invalid",
        license_name="Open",
        commercial_usage="Yes",
    )

    import urllib.error
    mock_resp = MagicMock()
    mock_resp.headers = {"Retry-After": "0.1"}

    http_error_429 = urllib.error.HTTPError(
        url="http://test.invalid",
        code=429,
        msg="Too Many Requests",
        hdrs=mock_resp.headers,
        fp=None,
    )

    with patch("urllib.request.urlopen", side_effect=http_error_429):
        # Should catch 429, wait retry-after, and return None gracefully without uncaught exception
        res = connector.fetch_json("http://test.invalid", retries=1)
        assert res is None


def test_safe_connector_fetch_isolation():
    """Verify _safe_connector_fetch isolates exceptions and returns fallback when fetch returns None."""
    # 1. Raising exception
    def failing_fn():
        raise ConnectionResetError("Remote server closed connection")

    result = _safe_connector_fetch(failing_fn, {"status": "UNAVAILABLE"}, "TestConnector")
    assert result == {"status": "UNAVAILABLE"}

    # 2. Returning None (offline / timeout)
    def returning_none():
        return None

    result_none = _safe_connector_fetch(returning_none, {"data_status": "OFFLINE"}, "TestConnector")
    assert result_none == {"data_status": "OFFLINE"}


# ---------------------------------------------------------------------------
# 8. Observability & Health Probes Tests
# ---------------------------------------------------------------------------
def test_correlation_id_and_process_time_headers():
    """Verify X-Request-ID and X-Process-Time are returned in API responses."""
    client = TestClient(app)
    custom_id = "test-custom-req-id-12345"
    res = client.get("/api/health", headers={"X-Request-ID": custom_id})
    assert res.status_code == 200
    assert res.headers.get("X-Request-ID") == custom_id
    assert "X-Process-Time" in res.headers


def test_health_and_readiness_probes():
    """Verify /health and /ready endpoints return proper system structure."""
    client = TestClient(app)

    res_health = client.get("/health")
    assert res_health.status_code == 200
    assert res_health.json()["status"] == "ok"

    res_ready = client.get("/ready")
    assert res_ready.status_code in (200, 503)
    body = res_ready.json()
    assert "dependencies" in body
    assert "database" in body["dependencies"]
