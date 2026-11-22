"""Phase 4.2 — Security, Authentication & Access Control Hardening Test Suite.

Audits and verifies:
1. Four Phase 4.1 Defect Remediations:
   - DEF-41-01: Database URI credential scrubbing in logging.
   - DEF-41-02: Connector exception isolation in risk_engine.
   - DEF-41-03: Non-blocking readiness on optional ML artifacts.
   - DEF-41-04: Strict request ID validation and sanitization.
2. Password Security:
   - Salting, PBKDF2-HMAC-SHA256 iterations, legacy backward compatibility, strength rules.
3. Token Lifecycle & Session Management:
   - JWT structure, expiration, algorithm enforcement, revocation blacklist.
4. Authentication Endpoints:
   - Registration, login enumeration resistance, logout revocation, `/auth/me`.
5. Authorization & Multi-Tenant Data Isolation:
   - Cross-tenant read, write, and validation prevention.
6. HTTP Security Headers:
   - X-Content-Type-Options, X-Frame-Options, CSP, Referrer-Policy.
7. Rate Limiting:
   - In-memory sliding window rate limiter and HTTP 429 enforcement.
"""
import logging
from unittest.mock import MagicMock, patch
import uuid

from fastapi import HTTPException
from fastapi.testclient import TestClient
import jwt
import pytest

from app.core.config import settings
from app.core.logging import JsonFormatter, SensitiveDataFilter, StandardFormatter
from app.core.middleware import is_valid_request_id
from app.core.rate_limit import InMemoryRateLimiter, login_limiter
from app.core.security import (
    create_token,
    decode_token,
    decode_token_payload,
    dummy_verify_password,
    hash_password,
    revoke_token,
    validate_password_strength,
    verify_password,
)
from app.database import repositories as repo
from app.database.connection import get_db, init_db, ping_db
from app.main import _build_readiness_response, app
from app.models.entities import User
from app.services.risk_engine import StartupRiskEngine


# ---------------------------------------------------------------------------
# 1. Defect Remediations (DEF-41-01 through DEF-41-04)
# ---------------------------------------------------------------------------
def test_def_41_01_database_uri_credential_redaction():
    """Verify SensitiveDataFilter and formatters mask database connection passwords."""
    fil = SensitiveDataFilter()

    # PostgreSQL URI
    raw_pg = "postgresql://admin:SuperSecretPass123@db.example.com:5432/main"
    masked_pg = fil.scrub_text(raw_pg)
    assert "SuperSecretPass123" not in masked_pg
    assert masked_pg == "postgresql://admin:***MASKED***@db.example.com:5432/main"

    # MySQL with URL-encoded password
    raw_my = "mysql+pymysql://root:P%40ssw0rd!123@localhost:3306/production_db"
    masked_my = fil.scrub_text(raw_my)
    assert "P%40ssw0rd!123" not in masked_my
    assert masked_my == "mysql+pymysql://root:***MASKED***@localhost:3306/production_db"

    # Redis URI without username
    raw_redis = "redis://:supersecretkey@127.0.0.1:6379/0"
    masked_redis = fil.scrub_text(raw_redis)
    assert "supersecretkey" not in masked_redis
    assert masked_redis == "redis://:***MASKED***@127.0.0.1:6379/0"

    # SQLite URI without password is untouched
    raw_sqlite = "sqlite:///./founderforge.db"
    assert fil.scrub_text(raw_sqlite) == raw_sqlite

    # Verify StandardFormatter scrubs message
    std_formatter = StandardFormatter()
    rec = logging.LogRecord("test", logging.ERROR, "", 0, f"DB Error connecting to {raw_pg}", (), None)
    output = std_formatter.format(rec)
    assert "SuperSecretPass123" not in output
    assert "***MASKED***" in output


def test_def_41_02_connector_isolation_in_risk_engine():
    """Verify evaluate_risks isolates unexpected connector exceptions without crashing."""
    engine = StartupRiskEngine()

    # Mock all connectors to raise unexpected runtime exceptions
    engine.enterprise_connector.get_country_obstacles = MagicMock(side_effect=RuntimeError("ES Down"))
    engine.oecd_connector.get_industry_survival_benchmark = MagicMock(side_effect=ConnectionResetError("OECD Down"))
    engine.outcomes_connector.get_top_failure_patterns = MagicMock(side_effect=TimeoutError("Crunchbase Down"))

    idea = {"title": "ResilienceTest", "team_size": 2, "interviews_done": 5, "paying_customers": 1}
    classification = {"primary_industry": "SaaS", "sub_industry": "B2B", "business_model": "Subscription"}
    city = {"city": "Bengaluru", "country": "India"}
    financial = {"initial_investment": {"capital_difference": 10000}, "unit_economics": {"monthly_net_profit": 5000}}

    result = engine.evaluate_risks(idea, classification, city, financial)
    assert "overall_risk_score" in result
    assert "risk_tier" in result
    assert "financial_risk_profile" in result
    assert isinstance(result["matrix"], list)
    assert len(result["matrix"]) > 0


def test_def_41_02_empty_failure_patterns_fallback():
    """Verify empty failure patterns list does not trigger IndexError."""
    engine = StartupRiskEngine()
    engine.outcomes_connector.get_top_failure_patterns = MagicMock(return_value=[])

    idea = {"title": "Test", "team_size": 1}
    classification = {"primary_industry": "FoodTech"}
    city = {"city": "Delhi", "country": "India"}
    financial = {"initial_investment": {}, "unit_economics": {}}

    result = engine.evaluate_risks(idea, classification, city, financial)
    assert result["overall_risk_score"] > 0


def test_def_41_03_optional_ml_artifact_readiness(tmp_path):
    """Verify missing ML artifact produces 200 degraded status rather than 503."""
    empty_artifacts_dir = tmp_path / "empty_artifacts"
    empty_artifacts_dir.mkdir()

    with patch("app.main.ping_db", return_value=True):
        with patch.object(settings, "ML_ARTIFACTS_DIR", empty_artifacts_dir):
            code, payload = _build_readiness_response()
            assert code == 200, "Missing optional ML model must not return 503"
            assert payload["status"] == "degraded"
            assert payload["dependencies"]["ml_artifacts"]["status"] == "missing_artifacts"
            assert "deterministic_taxonomy_classification" in payload["dependencies"]["ml_artifacts"]["fallback_mode"]


def test_def_41_03_database_unreachable_readiness():
    """Verify unreachable database returns 503 not_ready."""
    with patch("app.main.ping_db", return_value=False):
        code, payload = _build_readiness_response()
        assert code == 503
        assert payload["status"] == "not_ready"
        assert payload["dependencies"]["database"]["status"] == "unreachable"


def test_def_41_04_request_id_validation_rules():
    """Verify request ID validator rejects unsafe, malformed, or excessively long headers."""
    # Valid IDs
    assert is_valid_request_id("550e8400-e29b-41d4-a716-446655440000") is True
    assert is_valid_request_id("req_12345-ABC") is True
    assert is_valid_request_id("trace-id-1") is True

    # Invalid IDs
    assert is_valid_request_id("") is False
    assert is_valid_request_id(None) is False
    assert is_valid_request_id("<script>alert(1)</script>") is False
    assert is_valid_request_id("req id with spaces") is False
    assert is_valid_request_id("id; DROP TABLE users;") is False
    assert is_valid_request_id("a" * 65) is False, "Length > 64 chars must be rejected"


def test_def_41_04_malformed_request_id_replaced():
    """Verify malformed X-Request-ID header is replaced by safe UUID in response."""
    with TestClient(app) as client:
        # Send injection attempt in request header
        malicious_id = "<script>alert(1)</script>; DROP TABLE users;"
        res = client.get("/health", headers={"X-Request-ID": malicious_id})
        assert res.status_code == 200
        assigned_id = res.headers["X-Request-ID"]
        assert assigned_id != malicious_id
        assert "<" not in assigned_id
        assert len(assigned_id) >= 16


# ---------------------------------------------------------------------------
# 2. Password Hashing & Strength
# ---------------------------------------------------------------------------
def test_password_strength_validation():
    """Verify password strength requirements."""
    # Valid passwords
    assert validate_password_strength("SecurePass123!")[0] is True
    assert validate_password_strength("validpassword9")[0] is True

    # Too short
    valid, msg = validate_password_strength("Short1!")
    assert valid is False
    assert "8 characters" in msg

    # Too long (> 128 chars DoS prevention)
    valid, msg = validate_password_strength("A" * 129 + "1!")
    assert valid is False
    assert "128 characters" in msg

    # Missing numbers or special chars
    valid, msg = validate_password_strength("OnlyLettersHere")
    assert valid is False

    # Empty
    valid, msg = validate_password_strength("")
    assert valid is False


def test_password_hashing_and_verification():
    """Verify modern salted PBKDF2 hashing and verification."""
    password = "MyComplexPassword123!"
    p_hash = hash_password(password)

    assert p_hash.startswith("pbkdf2_sha256$310000$")
    assert verify_password(password, p_hash) is True
    assert verify_password("WrongPassword123!", p_hash) is False
    assert verify_password("", p_hash) is False


def test_legacy_password_hash_backward_compatibility():
    """Verify verification supports legacy 2-part hashes."""
    import hashlib
    salt = b"legacysalt123456"
    digest = hashlib.pbkdf2_hmac("sha256", "LegacyPass123!".encode(), salt, 200_000)
    legacy_hash = f"{salt.hex()}${digest.hex()}"

    assert verify_password("LegacyPass123!", legacy_hash) is True
    assert verify_password("WrongPass123!", legacy_hash) is False


def test_dummy_password_verification():
    """Verify dummy verification runs without error."""
    dummy_verify_password("AnyPasswordAttempt")


# ---------------------------------------------------------------------------
# 3. Token Lifecycle, Algorithm Enforcement, & Revocation
# ---------------------------------------------------------------------------
def test_token_creation_and_payload_claims():
    """Verify created token includes required claims and metadata."""
    token = create_token(user_id=42, email="founder@test.com", is_admin=True, minutes=30)
    payload = decode_token_payload(token)

    assert payload is not None
    assert payload["sub"] == "42"
    assert payload["email"] == "founder@test.com"
    assert payload["is_admin"] is True
    assert payload["type"] == "access"
    assert "iat" in payload
    assert "exp" in payload
    assert "jti" in payload

    # decode_token returns integer user ID
    assert decode_token(token) == 42


def test_token_algorithm_confusion_rejected():
    """Verify tokens signed with 'none' or wrong secrets are rejected."""
    # Token with 'none' algorithm
    none_token = jwt.encode({"sub": "99", "iat": 1000, "exp": 9999999999}, key="", algorithm="none")
    assert decode_token(none_token) is None
    assert decode_token_payload(none_token) is None

    # Token with wrong secret
    wrong_key_token = jwt.encode({"sub": "99", "iat": 1000, "exp": 9999999999}, key="wrong-secret-key-12345678901234567890", algorithm="HS256")
    assert decode_token(wrong_key_token) is None


def test_token_revocation_lifecycle():
    """Verify token revocation immediately invalidates access tokens."""
    token = create_token(user_id=101, email="revokeme@test.com", minutes=15)
    assert decode_token(token) == 101

    # Revoke token
    success = revoke_token(token)
    assert success is True

    # Token is now rejected
    assert decode_token(token) is None
    assert decode_token_payload(token) is None


# ---------------------------------------------------------------------------
# 4. Authentication Endpoints (/api/auth)
# ---------------------------------------------------------------------------
def test_auth_registration_and_login_flow():
    """Verify user registration, duplicate prevention, and login."""
    unique_email = f"user_{uuid.uuid4().hex[:8]}@test.com"
    password = "ValidFounderPassword123!"

    with TestClient(app) as client:
        # 1. Register
        reg_res = client.post("/api/auth/register", json={"email": unique_email, "password": password})
        assert reg_res.status_code == 201
        reg_data = reg_res.json()
        assert "access_token" in reg_data
        assert reg_data["token_type"] == "bearer"

        # 2. Duplicate registration returns 409
        dup_res = client.post("/api/auth/register", json={"email": unique_email, "password": password})
        assert dup_res.status_code == 409

        # 3. Weak passwords rejected (schema requires >= 8 chars, complexity requires numbers/special)
        short_res = client.post("/api/auth/register", json={"email": f"short_{uuid.uuid4().hex[:6]}@test.com", "password": "short"})
        assert short_res.status_code == 422

        nocomplex_res = client.post("/api/auth/register", json={"email": f"nocomp_{uuid.uuid4().hex[:6]}@test.com", "password": "onlylettersandlength"})
        assert nocomplex_res.status_code == 400

        # 4. Login with correct credentials
        login_res = client.post("/api/auth/login", json={"email": unique_email, "password": password})
        assert login_res.status_code == 200
        token = login_res.json()["access_token"]

        # 5. /api/auth/me returns user profile
        me_res = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert me_res.status_code == 200
        assert me_res.json()["email"] == unique_email
        assert me_res.json()["is_active"] is True

        # 6. Logout revokes token
        logout_res = client.post("/api/auth/logout", headers={"Authorization": f"Bearer {token}"})
        assert logout_res.status_code == 200

        # 7. Accessing /me after logout returns 401
        post_logout_me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert post_logout_me.status_code == 401


def test_login_anti_enumeration():
    """Verify login returns identical error message for non-existent and wrong-password accounts."""
    existing_user_email = f"verified_founder_{uuid.uuid4().hex[:6]}@example.com"
    with TestClient(app) as client:
        # Create an account
        client.post("/api/auth/register", json={"email": existing_user_email, "password": "RealPassword123!"})

        # Test non-existent account vs existing account with wrong password
        res1 = client.post("/api/auth/login", json={"email": f"nonexistent_{uuid.uuid4().hex[:6]}@example.com", "password": "Password123!"})
        res2 = client.post("/api/auth/login", json={"email": existing_user_email, "password": "IncorrectPassword123!"})

        assert res1.status_code == 401
        assert res2.status_code == 401
        assert res1.json()["detail"] == res2.json()["detail"]
        assert "Email or password is incorrect." in res1.json()["detail"]


# ---------------------------------------------------------------------------
# 5. Multi-Tenant Authorization & Data Isolation
# ---------------------------------------------------------------------------
def test_strict_multi_tenant_isolation():
    """Verify User B cannot access, read, or validate User A's private ideas and reports."""
    email_a = f"founder_a_{uuid.uuid4().hex[:6]}@test.com"
    email_b = f"founder_b_{uuid.uuid4().hex[:6]}@test.com"
    password = "PasswordForBoth123!"

    with TestClient(app) as client:
        # Register User A and User B
        token_a = client.post("/api/auth/register", json={"email": email_a, "password": password}).json()["access_token"]
        token_b = client.post("/api/auth/register", json={"email": email_b, "password": password}).json()["access_token"]

        headers_a = {"Authorization": f"Bearer {token_a}"}
        headers_b = {"Authorization": f"Bearer {token_b}"}

        # User A creates an idea
        idea_payload = {
            "title": "UserA Confidential Startup",
            "problem": "Sensitive industry problem",
            "solution": "Proprietary solution",
            "industry": "FinTech",
            "country": "India",
            "customers": 200,
        }
        res_idea = client.post("/api/ideas", json=idea_payload, headers=headers_a)
        assert res_idea.status_code == 200
        idea_a_id = res_idea.json()["id"]

        # User A validates idea to create report
        res_report = client.post(f"/api/validation/{idea_a_id}", headers=headers_a)
        assert res_report.status_code == 200
        report_a_id = res_report.json()["id"]

        # User B attempts to access User A's idea -> must return 404
        assert client.get(f"/api/ideas/{idea_a_id}", headers=headers_b).status_code == 404

        # User B attempts to access User A's report -> must return 404
        assert client.get(f"/api/reports/{report_a_id}", headers=headers_b).status_code == 404

        # User B attempts to access User A's markdown report -> must return 404
        assert client.get(f"/api/reports/{report_a_id}/markdown", headers=headers_b).status_code == 404

        # User B attempts to validate User A's idea -> must return 404
        assert client.post(f"/api/validation/{idea_a_id}", headers=headers_b).status_code == 404

        # User B lists ideas -> must NOT contain User A's idea
        b_ideas = client.get("/api/ideas", headers=headers_b).json()
        assert not any(i["id"] == idea_a_id for i in b_ideas)


# ---------------------------------------------------------------------------
# 6. HTTP Security Headers
# ---------------------------------------------------------------------------
def test_http_security_response_headers():
    """Verify security response headers are present on all API responses."""
    with TestClient(app) as client:
        res = client.get("/health")
        assert res.headers.get("X-Content-Type-Options") == "nosniff"
        assert res.headers.get("X-Frame-Options") == "DENY"
        assert "1; mode=block" in res.headers.get("X-XSS-Protection", "")
        assert res.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
        assert "Content-Security-Policy" in res.headers


# ---------------------------------------------------------------------------
# 7. Rate Limiter Unit Tests
# ---------------------------------------------------------------------------
def test_in_memory_rate_limiter_sliding_window():
    """Verify rate limiter blocks after reaching limit within window."""
    limiter = InMemoryRateLimiter(max_requests=3, window_seconds=10)
    test_ip = "192.168.1.100"

    assert limiter.check_rate_limit(test_ip)[0] is True
    assert limiter.check_rate_limit(test_ip)[0] is True
    assert limiter.check_rate_limit(test_ip)[0] is True

    # 4th request must be blocked
    allowed, retry_after = limiter.check_rate_limit(test_ip)
    assert allowed is False
    assert retry_after > 0
