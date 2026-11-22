# FounderForge AI 2.0 — Phase 4.2 Security & Authentication Architecture
## Security, Authentication & Access Control Hardening Documentation

**Version:** 2.0.0 (Phase 4.2)  
**Date:** November 22, 2026  
**Audience:** Security Engineers, Backend Architects, DevOps/SRE, and Independent QA Auditors  
**Classification:** Technical Security Specification  

---

## 1. Executive Summary

Phase 4.2 hardens FounderForge AI 2.0's authentication, authorization, logging, and API layer, establishing enterprise-grade defense-in-depth while preserving 100% of existing business intelligence capabilities, financial modeling authority, and React frontend compatibility.

### Key Milestones Achieved in Phase 4.2:
- **Full Remediation of Phase 4.1 Defects:** Remediated all four documented defects (`DEF-41-01`, `DEF-41-02`, `DEF-41-03`, `DEF-41-04`).
- **NIST/OWASP Password Hashing:** Salted PBKDF2-HMAC-SHA256 upgraded to **310,000 iterations**, with backward compatibility for legacy hashes.
- **Timing Anti-Enumeration Defense:** Constant-time dummy verification ensures identical execution latency for non-existent users and incorrect credentials.
- **Strict Multi-Tenant Isolation:** Enforced server-side ownership boundaries on ideas, reports, and validation actions. Cross-tenant snooping is eliminated even when `DEMO_MODE` is active.
- **Cryptographic Access Tokens & Revocation:** HS256 JWT tokens containing `jti`, `sub`, `email`, `iat`, `exp`, and `type="access"`, backed by an in-memory revocation blacklist for instant logout invalidation.
- **HTTP Security Response Headers:** Comprehensive defensive headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `X-XSS-Protection`, `Referrer-Policy`, `Content-Security-Policy`).
- **In-Memory Rate Limiting:** Sliding-window rate limiter protecting `/api/auth/login` (5 req/min) and `/api/auth/register` (10 req/min).
- **Test Suite Expansion:** **263 total tests passing (100% pass rate)** with **0 frontend files modified**.

---

## 2. Remediation of Phase 4.1 Findings

### DEF-41-01: Database URI Credential Redaction
- **Module:** `backend/app/core/logging.py`
- **Issue:** `SensitiveDataFilter` did not mask credentials embedded within database connection strings (e.g. `postgresql://admin:SecretPass123@db.prod:5432/main`).
- **Remediation:** Added regex pattern matching standard URI authority sections:
  ```python
  (
      re.compile(
          r"([a-zA-Z][a-zA-Z0-9+.-]+://(?:[^:\s/@]*:))([^@\s]+)(@)",
          re.IGNORECASE,
      ),
      r"\1***MASKED***\3",
  )
  ```
- **Coverage:** Tested against PostgreSQL, MySQL (including URL-encoded passwords such as `P%40ssw0rd`), Redis, and SQLite. Redaction is enforced across both `StandardFormatter` and `JsonFormatter`, including formatted exception tracebacks (`record.exc_text`).

### DEF-41-02: Connector Exception Isolation in Risk Engine
- **Module:** `backend/app/services/risk_engine.py`
- **Issue:** `StartupRiskEngine.evaluate_risks()` directly called connector methods without exception trapping. An uncaught network or programmatic exception would abort risk assessment.
- **Remediation:** Implemented `_safe_connector_call()` wrapping external invocations (`WorldBankEnterpriseSurveysConnector`, `OECDStartupsConnector`, `StartupOutcomesConnector`) with graceful fallbacks to verified local reference baselines (`ENTERPRISE_SURVEYS_BASELINE`, `OECD_STARTUP_BENCHMARKS`, `OUTCOME_STATISTICS`). Protected empty `failure_patterns` indexing (`failure_exhaustion_freq`).

### DEF-41-03: Optional ML Artifact Non-Blocking Readiness
- **Module:** `backend/app/main.py`
- **Issue:** The readiness probe `/ready` returned HTTP 503 if `industry_classifier.joblib` was missing, even though deterministic taxonomy classification is completely functional without it.
- **Remediation:** Decoupled readiness evaluation:
  - **Database Reachability:** Critical dependency. Returns HTTP 503 (`status="not_ready"`) if unreachable.
  - **ML Model Artifact:** Optional advisory dependency. Returns HTTP 200 (`status="degraded"`) if missing, explicitly disclosing that deterministic rule-based taxonomy classification is actively serving requests.

### DEF-41-04: Strict Request ID Validation & Sanitization
- **Module:** `backend/app/core/middleware.py`
- **Issue:** `CorrelationIdMiddleware` accepted arbitrary `X-Request-ID` headers without length or character set constraints, permitting log injection or header reflection.
- **Remediation:** Added `is_valid_request_id()` validating against `^[a-zA-Z0-9_\-]{1,64}$`. Any header that is empty, contains special characters (e.g. `<script>`, `;`, spaces, newlines), or exceeds 64 characters is immediately replaced with a fresh cryptographically secure UUID4.

---

## 3. Authentication Architecture & Password Security

### 3.1 Password Hashing Specification
FounderForge AI 2.0 utilizes Python's built-in `hashlib.pbkdf2_hmac` backed by OpenSSL C-runtime primitives:
- **Algorithm:** PBKDF2-HMAC-SHA256
- **Iteration Count:** 310,000 rounds (OWASP Password Storage Cheat Sheet & NIST SP 800-132)
- **Salt Generation:** 16 cryptographically secure random bytes via `os.urandom(16)`
- **Storage Format:** `pbkdf2_sha256$<iterations>$<salt_hex>$<digest_hex>`
- **Length / DoS Protection:** Maximum input length is clamped to 128 characters to prevent algorithmic complexity denial-of-service attacks. Minimum length is 8 characters.
- **Complexity Rules:** Requires at least one letter and at least one numeric digit or special character.

### 3.2 Backward Compatibility
`verify_password()` maintains dual-mode verification:
1. Modern 4-segment format: `pbkdf2_sha256$310000$<salt>$<digest>`
2. Legacy 2-segment format: `<salt>$<digest>` (verified at 200,000 iterations)
Legacy user records and existing seeded demo accounts verify without modification.

### 3.3 Anti-Enumeration & Constant-Time Verification
To prevent user enumeration via timing discrepancies:
- When a login attempt supplies an unregistered email, the system executes `dummy_verify_password()` with identical iteration complexity.
- Both invalid usernames and incorrect passwords return the identical HTTP 401 error message: `"Email or password is incorrect."`

---

## 4. Token Lifecycle & Session Management

### 4.1 Token Structure & Claims
Access tokens are signed using JSON Web Tokens (PyJWT):
```json
{
  "sub": "42",
  "email": "founder@example.com",
  "is_admin": false,
  "type": "access",
  "iat": 1732260000,
  "exp": 1732303200,
  "jti": "d6c4a861-55c3-4c91-9e22-83b5443fa48a"
}
```

### 4.2 Algorithm Enforcement
- Tokens are strictly verified against `settings.ALGORITHM` (`HS256`).
- PyJWT's `algorithms=[settings.ALGORITHM]` and `options={"require": ["sub", "exp", "iat"]}` prevent algorithm-confusion exploits (e.g. `alg: none` or public key confusion).

### 4.3 Instant Token Revocation (Logout)
- An in-memory `TokenRevocationRegistry` stores revoked JWT IDs (`jti`) until their natural expiration timestamp.
- `POST /api/auth/logout` extracts the bearer token and registers its `jti`.
- Subsequent requests with that token are rejected with HTTP 401 Unauthorized.
- Memory footprint is bounded: expired `jti` entries are automatically pruned during lookup cycles.

---

## 5. Multi-Tenant Authorization & Access Control

### 5.1 Ownership Enforcement Rules
Every resource access operation in `backend/app/database/repositories.py` verifies server-side tenant ownership:
- `Idea.user_id == current_user.id`
- `Report.user_id == current_user.id`

### 5.2 Tenant Boundary Protection
- **Idea Intakes:** User B querying `GET /api/ideas/{user_a_idea_id}` receives HTTP 404 Not Found.
- **Reports:** User B querying `GET /api/reports/{user_a_report_id}` receives HTTP 404 Not Found.
- **Markdown Export:** User B querying `GET /api/reports/{user_a_report_id}/markdown` receives HTTP 404 Not Found.
- **Validation Execution:** User B posting `POST /api/validation/{user_a_idea_id}` receives HTTP 404 Not Found.
- **Demo Mode Isolation:** In demo mode (`DEMO_MODE=true`), only unauthenticated requests (mapped to `demo@founderforge.local`) can view demo-seeded resources. Authenticated non-demo accounts are strictly isolated to their own records.

### 5.3 Administrative Privilege
The `User` model includes `is_admin = Column(Boolean, default=False)`. Administrative endpoints are protected via the `require_admin` FastAPI dependency.

---

## 6. API Security & Defensive Protections

### 6.1 Defensive HTTP Response Headers
`SecurityHeadersMiddleware` injects standard security headers on every response:
- `X-Content-Type-Options: nosniff`: Prevents MIME-type sniffing.
- `X-Frame-Options: DENY`: Prevents UI redressing and clickjacking.
- `X-XSS-Protection: 1; mode=block`: Activates browser XSS filtering.
- `Referrer-Policy: strict-origin-when-cross-origin`: Restricts referrer information leakage.
- `Permissions-Policy: geolocation=(), camera=(), microphone=()`: Disables high-risk hardware APIs.
- `Content-Security-Policy`: Default-src restricted to self with parameterized asset domains.

### 6.2 In-Memory Rate Limiting
- **Scope:** Single-process sliding-window rate limiter implemented in `backend/app/core/rate_limit.py`.
- **Thresholds:**
  - Login endpoint: 5 attempts per 60 seconds per IP.
  - Registration endpoint: 10 attempts per 60 seconds per IP.
- **Violation Response:** HTTP 429 Too Many Requests with standard `Retry-After: <seconds>` header.

---

## 7. Configuration & Secret Management

### 7.1 Startup Validation Rules (`Settings.validate_on_startup()`)
- `SECRET_KEY`:
  - In production, default value (`change-me-in-production`) aborts startup with `ValueError`.
  - In production, keys shorter than 32 characters abort startup with `ValueError`.
- `ALGORITHM`: Must be one of `["HS256", "HS384", "HS512"]`.
- `TOKEN_MINUTES`: Must be a positive integer.
- `CORS_ORIGINS`: In production, wildcard `*` with credentials enabled aborts startup.
- `DEMO_MODE`: Emits a production warning if enabled.

---

## 8. Database Schema & Migration Safety

### 8.1 Schema Adjustments
Two non-destructive boolean columns were added to the `users` table:
```sql
ALTER TABLE users ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT 1;
ALTER TABLE users ADD COLUMN is_admin BOOLEAN NOT NULL DEFAULT 0;
```
### 8.2 Safe SQLite Reflection
`init_db()` in `backend/app/database/connection.py` queries `PRAGMA table_info(users)` before execution. Existing users are preserved with `is_active=True` and `is_admin=False`.

---

## 9. Known Security Limitations & Deferred Scope

| Area | Current Implementation | Production Requirement | Scheduled Phase |
| :--- | :--- | :--- | :---: |
| **Distributed Rate Limiting** | In-memory sliding window | Redis / Distributed Key-Value Store | Phase 4.3 |
| **Distributed Token Revocation**| In-memory revocation registry | Redis / Centralized Session Store | Phase 4.3 |
| **Email Verification & Reset** | Documented unsupported | SMTP / SendGrid / AWS SES Service | Phase 4.3 |
| **Database Migrations** | Safe DDL PRAGMA reflection | Alembic versioned migrations | Phase 4.3 |
| **OAuth2 / Social Sign-In** | Local email/password JWT | Google / GitHub OAuth2 Providers | Backlog |

---

## 10. Production Deployment Security Checklist

Prior to production deployment:
1. Generate a 256-bit cryptographic secret:
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```
2. Set environment variables:
   - `ENVIRONMENT=production`
   - `DEBUG=false`
   - `DEMO_MODE=false`
   - `SECRET_KEY=<generated-secret>`
   - `DATABASE_URL=postgresql+psycopg2://user:pass@host:5432/dbname`
3. Configure HTTPS / TLS 1.3 termination at reverse proxy (Nginx / Cloudflare / AWS ALB) with HSTS enabled.
4. Set explicit domain list in `CORS_ORIGINS` (never wildcard).
