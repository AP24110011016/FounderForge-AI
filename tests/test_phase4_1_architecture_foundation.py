"""Phase 4.1 — Architecture & Production Foundation Test Suite.

Audits and verifies:
1. Centralized Configuration: typed settings, safe defaults, secret masking, and startup validation.
2. Application Lifecycle & Health: lifespan, /health (liveness), and /ready (dependency readiness).
3. Database Foundation: SQLite foreign keys, transaction rollback context, session lifecycle.
4. API Contracts & Error Handling: correlation IDs (X-Request-ID), custom domain exceptions, standardized errors.
5. Report Generation Resilience: external connector failure isolation and partial data tolerance.
6. Logging & Observability: sensitive data masking, correlation ID context propagation.
"""
import logging
import uuid
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.core.config import Settings
from app.core.exceptions import (
    EntityNotFoundError,
    FounderForgeException,
    ValidationError,
)
from app.core.logging import SensitiveDataFilter, get_correlation_id, set_correlation_id
from app.database.connection import engine, get_db, ping_db, transaction
from app.main import app
from app.services.report_generator import _safe_connector_fetch


# ---------------------------------------------------------------------------
# 1. Centralized Configuration Tests
# ---------------------------------------------------------------------------
def test_configuration_safe_defaults():
    """Verify default development configuration is safe and sane."""
    cfg = Settings()
    assert cfg.APP_NAME == "FounderForge AI 2.0"
    assert cfg.APP_VERSION == "2.0.0"
    assert cfg.ENVIRONMENT in ["development", "test", "staging", "production"]
    assert cfg.DATABASE_URL.startswith("sqlite") or cfg.DATABASE_URL.startswith("postgres")
    assert cfg.ML_OUTCOME_PREDICTION_ENABLED is False, "Outcome model must remain disabled by policy"

    # Verify secret masking
    sanitized = cfg.get_sanitized_config()
    assert sanitized["secret_key"] == "***MASKED***"
    assert "password" not in str(sanitized).lower()


def test_configuration_production_validation_catches_default_secret():
    """Verify startup validation raises error in production if default secret is used."""
    prod_cfg = Settings()
    prod_cfg.ENVIRONMENT = "production"
    prod_cfg.SECRET_KEY = "change-me-in-production"

    with pytest.raises(ValueError, match="SECRET_KEY must be changed"):
        prod_cfg.validate_on_startup()


def test_configuration_production_validation_catches_short_secret():
    """Verify startup validation raises error in production if secret is too short."""
    prod_cfg = Settings()
    prod_cfg.ENVIRONMENT = "production"
    prod_cfg.SECRET_KEY = "short_key_123"

    with pytest.raises(ValueError, match="at least 32 characters"):
        prod_cfg.validate_on_startup()


# ---------------------------------------------------------------------------
# 2. Application Lifecycle & Health Probes
# ---------------------------------------------------------------------------
def test_health_endpoints_liveness():
    """Verify both /health and /api/health return 200 OK with application identity."""
    with TestClient(app) as client:
        for path in ["/health", "/api/health"]:
            res = client.get(path)
            assert res.status_code == 200, f"Failed on path {path}"
            data = res.json()
            assert data["status"] == "ok"
            assert data["app"] == "FounderForge AI 2.0"
            assert data["version"] == "2.0.0"
            assert "environment" in data


def test_readiness_probe_success():
    """Verify /ready and /api/ready check dependencies and return 200 when ready."""
    with TestClient(app) as client:
        for path in ["/ready", "/api/ready"]:
            res = client.get(path)
            assert res.status_code == 200
            data = res.json()
            assert data["status"] == "ready"
            deps = data["dependencies"]
            assert deps["database"]["status"] == "ok"
            assert deps["ml_artifacts"]["status"] == "ok"
            assert deps["cache_storage"]["status"] == "ok"


# ---------------------------------------------------------------------------
# 3. Database Foundation Tests
# ---------------------------------------------------------------------------
def test_database_ping_helper():
    """Verify ping_db() returns True for healthy connection."""
    assert ping_db() is True


def test_sqlite_foreign_keys_enabled():
    """Verify foreign keys are enforced on SQLite connections."""
    with engine.connect() as conn:
        result = conn.execute(text("PRAGMA foreign_keys;")).scalar()
        assert result == 1, "SQLite foreign keys must be active (PRAGMA foreign_keys=1)"


def test_database_transaction_context_manager_commit():
    """Verify transaction context commits successfully on normal execution."""
    db = next(get_db())
    try:
        with transaction(db):
            val = db.execute(text("SELECT 42;")).scalar()
            assert val == 42
    finally:
        db.close()


def test_database_transaction_context_manager_rollback():
    """Verify transaction context rolls back on exception without corrupting session."""
    db = next(get_db())
    try:
        with pytest.raises(ZeroDivisionError):
            with transaction(db):
                _ = 1 / 0
    finally:
        db.close()


# ---------------------------------------------------------------------------
# 4. API Contract & Error Handling Tests
# ---------------------------------------------------------------------------
def test_request_correlation_id_middleware():
    """Verify every API response contains an X-Request-ID header."""
    with TestClient(app) as client:
        res = client.get("/health")
        assert "X-Request-ID" in res.headers
        assigned_id = res.headers["X-Request-ID"]
        assert len(assigned_id) >= 16

        # Custom correlation ID from client is preserved
        custom_id = str(uuid.uuid4())
        res_custom = client.get("/health", headers={"X-Request-ID": custom_id})
        assert res_custom.headers["X-Request-ID"] == custom_id


def test_custom_exception_handler_contract():
    """Verify FounderForgeException returns structured JSON with error_code and detail."""
    # Test via an endpoint or by invoking handler directly
    from app.core.exceptions import EntityNotFoundError
    exc = EntityNotFoundError("Test idea not found", code="IDEA_NOT_FOUND")
    assert exc.status_code == 404
    payload = exc.to_dict(request_id="test-req-123")
    assert payload["detail"] == "Test idea not found"
    assert payload["error_code"] == "IDEA_NOT_FOUND"
    assert payload["request_id"] == "test-req-123"


def test_http_exception_preserves_frontend_contract():
    """Verify 404 on non-existent idea returns detail string matching frontend expectations."""
    with TestClient(app) as client:
        res = client.get("/api/ideas/999999999")
        assert res.status_code == 404
        data = res.json()
        assert "detail" in data
        assert "not found" in data["detail"].lower()
        assert "error_code" in data
        assert "request_id" in data


# ---------------------------------------------------------------------------
# 5. Report Generation Connector Isolation
# ---------------------------------------------------------------------------
def test_safe_connector_fetch_isolates_crashes():
    """Verify unexpected connector failure does not crash report generation."""
    def broken_connector():
        raise ConnectionResetError("Connection abruptly closed by remote peer")

    fallback = {"status": "UNAVAILABLE", "rates": {"INR": 83.50}}
    result = _safe_connector_fetch(broken_connector, fallback, "MockConnector")
    assert result == fallback
    assert result["status"] == "UNAVAILABLE"


# ---------------------------------------------------------------------------
# 6. Logging & Observability Tests
# ---------------------------------------------------------------------------
def test_sensitive_data_filter_masks_credentials():
    """Verify passwords, tokens, and authorization headers are masked by logger."""
    fil = SensitiveDataFilter()

    rec1 = logging.LogRecord("test", logging.INFO, "", 0, "User password: secretPassword123!", (), None)
    fil.filter(rec1)
    assert "secretPassword123!" not in rec1.msg
    assert "***MASKED***" in rec1.msg

    rec2 = logging.LogRecord("test", logging.INFO, "", 0, "Authorization Bearer eyJhbGciOiJIUzI1NiJ9.test", (), None)
    fil.filter(rec2)
    assert "eyJhbGciOiJIUzI1NiJ9" not in rec2.msg
    assert "***MASKED_TOKEN***" in rec2.msg


def test_correlation_id_contextvar_propagation():
    """Verify correlation ID contextvar sets and clears cleanly."""
    set_correlation_id("test-corr-456")
    assert get_correlation_id() == "test-corr-456"
    set_correlation_id(None)
    assert get_correlation_id() is None
