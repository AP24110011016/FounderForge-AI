# FounderForge AI 2.0 — Phase 4.4 Backend & API Reliability Engineering Specification

**Document Version:** 1.0.0  
**Phase:** 4.4 — Backend & API Reliability Engineering  
**Status:** Approved & Implemented  
**Date:** 2026-11-22  
**Target Architecture:** FastAPI REST API, SQLite WAL Concurrency, Python In-Process Reliability Layer

---

## 1. API Architecture

FounderForge AI 2.0 provides an intelligent decision-support backend built on FastAPI and SQLAlchemy. The platform serves startup feasibility analysis, market research, financial forecasts, and multi-source evidence generation.

### 1.1 Architectural Principles
1. **Frontend Contract Immutability**: All existing API routes, parameters, and response bodies are strictly preserved. The frontend consumes JSON responses with zero structural regressions.
2. **Standardized Error Responses**: Errors consistently propagate `detail`, `error_code`, and `request_id`, ensuring frontend error handlers render readable messages while logging correlation IDs for diagnostics.
3. **Defense-in-Depth Resource Protection**: Middleware layers intercept oversized payloads (HTTP 413), inject latency tracking headers (`X-Process-Time`), validate request IDs (`X-Request-ID`), and enforce defensive HTTP security headers.
4. **Resilient Connector Isolation**: Upstream external data sources (World Bank, OECD, GEM, Data.gov.in) are isolated via bounded timeouts, jittered exponential backoffs, and fallback dictionaries, preventing network failures from breaking reports.
5. **Multi-Tenant State Safety**: Strict user-scoped isolation across queries, background tasks, and idempotency stores prevents cross-tenant data leakage.

```mermaid
flowchart TD
    Client["Client (Browser / React 18 SPA)"] --> SM["RequestSizeLimitMiddleware (Max 5MB)"]
    SM --> SH["SecurityHeadersMiddleware"]
    SH --> CM["CorrelationIdMiddleware (X-Request-ID)"]
    CM --> LM["RequestLoggingMiddleware (X-Process-Time)"]
    LM --> Router{"FastAPI Route Dispatcher"}
    
    Router --> AuthRoute["/api/auth (Login, Register, Me)"]
    Router --> IdeasRoute["/api/ideas (Intake, List, Get)"]
    Router --> ValRoute["/api/validation (Report Generation)"]
    Router --> ReportsRoute["/api/reports (History, Markdown)"]
    Router --> TasksRoute["/api/tasks (Async Task Status)"]
    Router --> HealthRoute["/health, /ready (Probes)"]

    ValRoute --> IdempMgr["IdempotencyManager (User Scoped)"]
    ValRoute --> ReportGen["ReportGenerator (9-Stage Pipeline)"]
    ValRoute --> TaskMgr["TaskManager (ThreadPoolExecutor)"]
    
    ReportGen --> FormulaEngine["FormulaEngine (Financial Authority)"]
    ReportGen --> Connectors["External Connectors (WDI, ES, GEM, OECD)"]
    ReportGen --> Repositories["Repositories Layer (Atomic Transactions)"]
    Repositories --> DB[("SQLite Database (WAL Mode)")]
```

---

## 2. API Endpoint Inventory

| Method | Endpoint Path | Auth Required | Request Schema | Response Schema | Database / External Dependencies | Expected Errors |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `GET` | `/health`, `/api/health` | None | None | `HealthOut` | None | None |
| `GET` | `/ready`, `/api/ready` | None | None | `ReadinessOut` | Database ping, ML artifacts check | `503` (DB offline) |
| `POST` | `/api/auth/register` | None (Rate Limited) | `RegisterIn` | `TokenOut` | `users` table | `400` (Weak pwd), `409` (Exists), `422`, `429` |
| `POST` | `/api/auth/login` | None (Rate Limited) | `LoginIn` | `TokenOut` | `users` table | `401` (Invalid), `403` (Inactive), `422`, `429` |
| `POST` | `/api/auth/logout` | Optional Bearer | None | `MessageResponse` | Token Revocation Store | None |
| `GET` | `/api/auth/me` | Bearer Token / Demo | None | `UserOut` | `users` table | `401`, `403` |
| `POST` | `/api/ideas` | Bearer Token / Demo | `IdeaIn` | `IdeaOut` | `ideas` table, `IdempotencyManager` | `401`, `409` (Conflict), `413`, `422` |
| `GET` | `/api/ideas` | Bearer Token / Demo | Query: `limit`, `offset` | `list[IdeaOut]` | `ideas` table (composite indexed) | `401`, `422` |
| `GET` | `/api/ideas/{idea_id}` | Bearer Token / Demo | Path: `idea_id` | `IdeaOut` | `ideas` table (tenant isolated) | `401`, `404` |
| `POST` | `/api/validation/{idea_id}` | Bearer Token / Demo | Path: `idea_id`, Header: `Idempotency-Key` | `ReportOut` | `ideas`, `reports` tables, 7 Connectors | `401`, `404`, `409`, `422`, `503` |
| `POST` | `/api/validation/{idea_id}/async` | Bearer Token / Demo | Path: `idea_id` | `TaskStatusOut` | `task_manager`, ThreadPoolExecutor | `401`, `404`, `422` |
| `GET` | `/api/tasks/{task_id}` | Bearer Token / Demo | Path: `task_id` | `TaskStatusOut` | `task_manager` (tenant isolated) | `401`, `404` |
| `GET` | `/api/reports` | Bearer Token / Demo | Query: `limit`, `offset` | `list[ReportOut]` | `reports` table (composite indexed) | `401`, `422` |
| `GET` | `/api/reports/{report_id}` | Bearer Token / Demo | Path: `report_id` | `ReportOut` | `reports` table (tenant isolated) | `401`, `404` |
| `GET` | `/api/reports/{report_id}/markdown` | Bearer Token / Demo | Path: `report_id` | `text/plain` | `reports` table (tenant isolated) | `401`, `404` |
| `POST` | `/api/classification/analyze` | None | `ClassifyIn` | `dict` | ML Classifier / Taxonomy fallback | `422` |
| `GET` | `/api/classification/categories` | None | None | `dict` | Static Category Reference | None |
| `GET` | `/api/city-intelligence/profile` | None | Query: `city`, `state` | `dict` | Municipal Database | `422` |
| `POST` | `/api/city-intelligence/suitability`| None | `CityQueryIn` | `dict` | Municipal Database, Cost Index | `422` |
| `GET` | `/api/market/{idea_id}` | Bearer Token / Demo | Path: `idea_id` | `dict` | `reports` table | `401`, `404` |
| `GET` | `/api/competitors/{idea_id}` | Bearer Token / Demo | Path: `idea_id` | `dict` | `reports` table | `401`, `404` |
| `POST` | `/api/forecasts/scenario` | None | `ScenarioIn` | `dict` | `FormulaEngine` (Stateless) | `422` |
| `GET` | `/api/datasets` | None | None | `dict` | `dataset_registry` | None |
| `GET` | `/api/datasets/{dataset_id}` | None | Path: `dataset_id` | `dict` | `dataset_registry` | `404` |

---

## 3. Error Response Conventions

All API errors return a standard JSON structure that guarantees complete frontend compatibility while facilitating production debugging.

### 3.1 Error Payload Schema
```json
{
  "detail": "Human-readable error explanation",
  "error_code": "STABLE_ERROR_ENUM_CODE",
  "request_id": "c1f7a4e2-9b2f-412d-8b01-52718a29b3c4",
  "errors": []
}
```

### 3.2 Standard Error Codes & Status Codes
- **`400 Bad Request`**: `BAD_REQUEST`, `PASSWORD_TOO_WEAK`
- **`401 Unauthorized`**: `AUTHENTICATION_REQUIRED`, `SESSION_EXPIRED`
- **`403 Forbidden`**: `FORBIDDEN`, `ACCOUNT_INACTIVE`, `ADMIN_REQUIRED`
- **`404 Not Found`**: `NOT_FOUND`, `IDEA_NOT_FOUND`, `REPORT_NOT_FOUND`
- **`409 Conflict`**: `CONFLICT`, `EMAIL_ALREADY_EXISTS`, `IDEMPOTENT_OPERATION_IN_PROGRESS`, `DATA_INTEGRITY_CONFLICT`
- **`413 Payload Too Large`**: `PAYLOAD_TOO_LARGE`
- **`422 Unprocessable Entity`**: `VALIDATION_ERROR` (with field path in `detail`)
- **`429 Too Many Requests`**: `RATE_LIMIT_EXCEEDED` (with `Retry-After` header)
- **`502 Bad Gateway`**: `EXTERNAL_SERVICE_ERROR`
- **`503 Service Unavailable`**: `DATABASE_UNAVAILABLE`
- **`504 Gateway Timeout`**: `GATEWAY_TIMEOUT`
- **`500 Internal Server Error`**: `INTERNAL_SERVER_ERROR` (masked in production)

---

## 4. Request Validation Guardrails

To prevent malicious or malformed inputs from reaching expensive analytical calculations or overflowing database storage, Pydantic schemas enforce bounds:

1. **`IdeaIn`**:
   - `title`: 2 to 200 characters.
   - `problem` & `solution`: Maximum 5,000 characters each.
   - `description`: Maximum 10,000 characters.
   - `budget_amount`: $\ge 0.0$ and $\le 100,000,000,000.0$ (₹10,000 Crore).
   - `customers`: $0$ to $100,000,000$.
   - `monthly_costs`: $\ge 0.0$ and $\le 100,000,000,000.0$.
2. **`ScenarioIn`**:
   - `monthly_growth`: $-1.0$ ($-100\%$) to $10.0$ ($+1000\%$).
   - `monthly_churn`: $0.0$ ($0\%$) to $1.0$ ($100\%$).
   - `months`: $1$ to $120$ months.
3. **`ClassifyIn`**:
   - `text`: 1 to 10,000 characters.
4. **`RequestSizeLimitMiddleware`**:
   - Checks incoming `Content-Length`. If $> 5,242,880$ bytes (5 MB), immediately halts request processing with HTTP 413.

---

## 5. Connector Resilience & Provenance Tracking

`backend/app/services/connectors/base_connector.py` implements:

1. **Explicit Timeouts**: Driven by `settings.CONNECTOR_TIMEOUT_SECONDS` (default: 5s).
2. **Bounded Retries**: Driven by `settings.CONNECTOR_MAX_RETRIES` (default: 1 retry).
3. **Jittered Exponential Backoff**:
   $$\text{sleep} = \text{backoff\_factor} \times 2^{\text{attempt}} + \mathcal{U}(0.05, 0.20)$$
4. **HTTP 429 & Retry-After**: Inspects the `Retry-After` header. If $\le 2.0$ seconds, waits and retries once; otherwise terminates immediately to avoid amplifying upstream rate limits.
5. **Exception Recovery**: Catches `URLError`, `TimeoutError`, `ConnectionResetError`, `RemoteDisconnected`, `JSONDecodeError`, and `UnicodeDecodeError`.
6. **Strict Provenance Integrity**:
   - `LIVE_RETRIEVED`: Successfully fetched from live remote API in current session.
   - `CACHED`: Read from disk-backed cache within valid TTL window.
   - `REFERENCE_BASELINE`: Offline verified statistical baseline snapshot.
   - `MODEL_ESTIMATE`: Calculated via deterministic unit economics / taxonomy.
   - `FOUNDER_PROVIDED`: Self-reported founder input from idea intake.
   - `UNAVAILABLE`: Remote source failed and no baseline exists.

---

## 6. Report Generation Lifecycle & Failure Isolation

The report generator (`backend/app/services/report_generator.py`) coordinates a 9-stage analysis:
1. **Intake & Profile Canonicalization**: Constructs immutable `analysis_profile` (`MappingProxyType`).
2. **AI Classification**: Industry, sub-industry, business model, and buyer/user personas.
3. **City Intelligence**: Municipal cost index, infrastructure, and location suitability.
4. **Market Research**: Defensible TAM / SAM / SOM with bottom-up verification.
5. **Competitor Intelligence**: Direct competitors, substitutes, and verified websites.
6. **Financial Intelligence**: FormulaEngine unit economics, capital deficit, and break-even modeling.
7. **Feasibility Scoring**: Multidimensional scoring across market, product, and financial viability.
8. **Roadmap Generation**: Stage-gated execution plan (30/60/90/180 days).
9. **SWOT & Quantified Risk Assessment**: Downside Shock Resilience and evidence claims registration.

### Fault Isolation:
All external connectors are executed via `_safe_connector_fetch()`:
```python
def _safe_connector_fetch(fetch_fn: Callable[[], Any], fallback: Any, source_name: str = "external") -> Any:
    try:
        res = fetch_fn()
        return res if res is not None else fallback
    except Exception as e:
        logger.warning(f"Resilient isolation: external connector {source_name} failed: {e}. Falling back gracefully.")
        return fallback
```
If an individual data source fails or times out, the report pipeline substitutes the fallback dictionary and marks the provenance record `UNAVAILABLE`, allowing the overall report to complete successfully.

---

## 7. Database Access Patterns & Transaction Boundaries

1. **Connection Lifecycle (`get_db`)**: FastAPI dependency yielding a clean `Session` with guaranteed closure in a `finally` block, recycling pooled SQLite connections.
2. **Atomic Rollback Guards (`repositories.py`)**: All write methods (`create_user`, `create_idea`, `create_report`) wrap operations in `try/except/rollback/raise` blocks, preventing partial commits.
3. **Multi-Tenant Scoping**: All queries explicitly filter by `user_id == user.id`. Demo user access is isolated to demo records or explicit demo fallbacks.
4. **Composite B-Tree Indexes**: Leveraging Phase 4.3 indexes (`ix_ideas_user_id_created_at`, `ix_reports_user_id_created_at`) for fast timeline pagination.

---

## 8. Pagination Strategy

Endpoints returning lists of records (`/api/ideas`, `/api/reports`) implement pagination:

- **Query Parameters**:
  - `limit: int = Query(default=50, ge=1, le=100)`
  - `offset: int = Query(default=0, ge=0)`
- **Response Headers**:
  - `X-Total-Count`: Total number of records accessible to user.
  - `X-Page-Limit`: Page size applied.
  - `X-Page-Offset`: Starting offset.
- **Frontend Compatibility**: The response body remains `list[IdeaOut]` or `list[ReportOut]`. Existing frontend code expecting an array does not break.

---

## 9. Idempotency Implementation

Expensive write operations (`POST /api/ideas`, `POST /api/validation/{idea_id}`) support the `Idempotency-Key` HTTP header.

### 9.1 Mechanism (`backend/app/core/idempotency.py`)
1. **User Scoping**: Keys are namespaced by user ID (`{user_id}:{idempotency_key}`).
2. **State Machine**:
   - `IN_PROGRESS`: If a concurrent request arrives with the same key, it returns HTTP 409 Conflict (`IDEMPOTENT_OPERATION_IN_PROGRESS`).
   - `COMPLETED`: Subsequent requests with the same key replay the cached response with header `Idempotent-Replay: true`.
3. **Rapid Double-Click Guard**: On `POST /api/validation/{idea_id}`, if no key is provided and a report was generated within the last 5 seconds, the existing report is replayed with `X-Dedup-Replay: true`.

---

## 10. Background Processing Decisions

- **Synchronous Compatibility**: The primary `POST /api/validation/{idea_id}` endpoint remains synchronous to preserve 100% compatibility with the React frontend.
- **Asynchronous Alternative**: Added `POST /api/validation/{idea_id}/async` which returns `202 Accepted` and a `task_id`.
- **Task Inspection**: Added `GET /api/tasks/{task_id}` for task state monitoring (`PENDING`, `RUNNING`, `COMPLETED`, `FAILED`).
- **Infrastructure Scope**: Implemented via Python's in-process `ThreadPoolExecutor` and thread-safe `TaskManager`. Distributed brokers (Redis, Celery) were intentionally avoided to maintain zero external infrastructure dependencies.

---

## 11. Concurrency Limitations

1. **Single-Process Scope**: In-memory rate limiting, task tracking, and idempotency caching are scoped to the running Python process.
2. **SQLite File Concurrency**: SQLite WAL mode supports simultaneous concurrent readers and a single concurrent writer with 5,000ms busy wait. Multi-worker scaling will migrate to PostgreSQL in Phase 5.

---

## 12. Resource Protection

- Maximum request body: 5 MB (`MAX_REQUEST_BODY_BYTES = 5242880`).
- Maximum string lengths: 200 chars for titles, 5,000 chars for problems/solutions, 10,000 chars for descriptions.
- Maximum financial values: ₹10,000 Crore.
- Maximum pagination page size: 100 items per request.

---

## 13. Logging & Diagnostics

- **Correlation ID Tracking**: `X-Request-ID` validated and bound to contextvars; propagated in all responses.
- **Process Latency**: `X-Process-Time` measured and injected on all HTTP responses.
- **Sensitive Data Masking**: `SensitiveDataFilter` scrubs passwords, JWT tokens, Bearer headers, database URI passwords, and API keys.

---

## 14. Known Limitations

1. **Single-Process Task Manager**: Background tasks running via `POST /api/validation/{idea_id}/async` are stored in memory and do not persist across server process restarts.
2. **In-Memory Idempotency**: Idempotency cache expires after 1 hour (TTL: 3600s) and does not persist across application restarts.
3. **SQLite Serialized Writes**: While WAL mode allows non-blocking concurrent reads, high write concurrency (>100 simultaneous report generations) is bounded by SQLite's single-writer architecture.

---

## 15. Operational Commands & Verification Runbook

### Run Phase 4.4 Test Suite
```powershell
.venv\Scripts\python -m pytest tests/test_phase4_4_api_reliability.py -v
```

### Run Full Test Suite
```powershell
.venv\Scripts\python -m pytest -q
```

### Run 10-Archetype Regression Test
```powershell
$env:PYTHONPATH="backend"
.venv\Scripts\python scratch/test_archetypes_regression.py
```

### Build Frontend
```powershell
cd frontend
npm run build
```
