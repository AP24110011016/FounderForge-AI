# FounderForge AI 2.0 — Phase 4.1 Architecture & Production Foundation

**Version:** `v4.1.0-foundation`  
**Date:** November 2026  
**Status:** Implemented & Verified (244 / 244 backend tests passing, production frontend build verified)

---

## 1. Architecture Overview

FounderForge AI 2.0 follows a strict four-layer architecture ensuring clear separation of concerns, testability, and enterprise maintainability:

```mermaid
flowchart TD
    subgraph Presentation ["Presentation Layer"]
        UI["React 18 + Vite (Port 5173)<br/>100% Preserved UI Components"]
    end

    subgraph API ["A. API Layer (FastAPI)"]
        Routes["REST API Route Handlers<br/>(/api/ideas, /api/validation, /api/reports, etc.)"]
        MW["Middlewares:<br/>CorrelationIdMiddleware (X-Request-ID)<br/>RequestLoggingMiddleware<br/>CORSMiddleware"]
        Handlers["Centralized Exception Handlers:<br/>FounderForgeException, HTTPException, RequestValidationError"]
        Health["System Health & Readiness Probes<br/>(/health, /ready, /api/health, /api/ready)"]
    end

    subgraph Business ["B. Business Logic Layer"]
        Profile["Canonical Startup Profile Builder (startup_profile.py)"]
        Classify["Specialized 3-Tier Classification Engine (classification_engine.py)"]
        Formula["FormulaEngine (Sole Financial Authority, formula_engine.py)"]
        Feasibility["12-Factor Feasibility Index (validator.py)"]
        Risk["Multi-Sector Statutory Risk Engine (risk_engine.py)"]
        Roadmap["30/60/90/180-Day Execution Engine (roadmap_generator.py)"]
        ReportOrch["Report Orchestrator (report_generator.py)"]
    end

    subgraph DataAccess ["C. Data Access Layer"]
        Repo["Repositories (repositories.py)<br/>Rollback Guards & Demo Fallbacks"]
        Models["SQLAlchemy 2.0 Entities (entities.py)<br/>User, Idea, Report, DatasetRegistryEntry"]
        Tx["Transaction Context Manager (transaction)"]
    end

    subgraph Infrastructure ["D. Infrastructure Layer"]
        Config["Centralized Settings (config.py)<br/>Typed Env Vars, Startup Validation, Secret Masking"]
        DB["Database Engine (connection.py)<br/>SQLite Foreign Keys Pragma, Pool Pre-Ping"]
        Log["Logging Engine (logging.py)<br/>SensitiveDataFilter, Correlation ID ContextVars"]
        Connectors["7 External Connectors (base_connector.py)<br/>WorldBank, OECD, GEM, ExchangeRate, DataGov"]
        Cache["Disk Cache Storage (ml/data/cache)"]
    end

    UI -->|"HTTP / REST API (JSON)"| MW
    MW --> Routes
    Routes --> Handlers
    Routes --> Profile
    Routes --> Repo
    Profile --> Classify
    ReportOrch --> Formula
    ReportOrch --> Feasibility
    ReportOrch --> Risk
    ReportOrch --> Connectors
    Repo --> Tx
    Tx --> Models
    Models --> DB
    Connectors --> Cache
```

---

## 2. Repository Structure

```
FounderForge-AI/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── deps.py               # Dependency injection (get_current_user, get_db)
│   │   │   └── routes/               # API route handlers
│   │   │       ├── auth.py           # Registration & JWT authentication
│   │   │       ├── city_intelligence.py
│   │   │       ├── classification.py # 3-tier taxonomy analysis
│   │   │       ├── competitors.py    # Curated competitor matrices
│   │   │       ├── datasets.py       # Dataset registry endpoints
│   │   │       ├── forecasts.py      # Unit economics scenarios
│   │   │       ├── ideas.py          # Idea intake CRUD
│   │   │       ├── market.py         # TAM/SAM/SOM market sizing
│   │   │       ├── reports.py        # Report retrieval & Markdown export
│   │   │       ├── validation.py     # End-to-end report generation trigger
│   │   │       └── _section.py       # Helper for modular report extraction
│   │   ├── core/
│   │   │   ├── config.py             # Centralized Settings with startup validation
│   │   │   ├── exceptions.py         # Application domain exception hierarchy
│   │   │   ├── logging.py            # Structured logging, scrubbing filter & correlation
│   │   │   ├── middleware.py         # CorrelationIdMiddleware & RequestLoggingMiddleware
│   │   │   └── security.py           # PBKDF2 password hashing & PyJWT tokens
│   │   ├── database/
│   │   │   ├── connection.py         # SQLAlchemy engine, session generator, foreign keys
│   │   │   └── repositories.py       # Data access repositories with transaction guards
│   │   ├── models/
│   │   │   └── entities.py           # SQLAlchemy declarative entities
│   │   ├── schemas/
│   │   │   ├── canonical_startup.py  # Frozen canonical startup profile schema
│   │   │   └── schemas.py            # Pydantic v2 request/response schemas
│   │   ├── services/
│   │   │   ├── connectors/           # 7 external data connectors with TTL caching
│   │   │   ├── city_intelligence.py  # Municipal economic tier evaluation
│   │   │   ├── classification_engine.py
│   │   │   ├── competitor_engine.py
│   │   │   ├── dataset_registry.py
│   │   │   ├── evidence_registry.py  # 6-way reliability status registry
│   │   │   ├── financial_engine.py
│   │   │   ├── formula_engine.py     # Sole mathematical authority
│   │   │   ├── market_research.py
│   │   │   ├── recommendation_engine.py
│   │   │   ├── report_generator.py   # Master 11-section investor report pipeline
│   │   │   ├── risk_engine.py
│   │   │   ├── roadmap_generator.py
│   │   │   ├── startup_profile.py
│   │   │   ├── stress_test_engine.py
│   │   │   ├── swot_engine.py
│   │   │   └── validator.py          # 12-factor feasibility evaluation
│   │   └── utils/
│   │       └── ml_loader.py          # Safe ML model inference loader
│   ├── .env.example                  # Sanitized environment template
│   └── requirements.txt              # Backend Python dependencies
├── frontend/                         # React 18 + Vite SPA (100% preserved)
├── ml/                               # Offline ML model training & evaluation
│   ├── artifacts/                    # metrics.json, industry_classifier.joblib
│   └── data/                         # Datasets & disk-backed cache
├── docs/                             # Architecture documentation
└── tests/                            # Pytest test suite (244 tests passing)
```

---

## 3. Backend Startup Procedure

### Prerequisites
- Python 3.11 or 3.12 (Virtualenv recommended)
- SQLite (built-in) or PostgreSQL 15+

### Local Development Startup
```powershell
# 1. Navigate to repository root
cd FounderForge-AI

# 2. Activate virtual environment
.venv\Scripts\Activate.ps1

# 3. Set Python path
$env:PYTHONPATH="backend;."

# 4. Start Uvicorn development server
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

---

## 4. Frontend Startup Procedure

### Prerequisites
- Node.js 18+ or 20+
- npm 9+

### Startup
```powershell
cd FounderForge-AI\frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```
Frontend proxies all `/api/*` traffic automatically to `http://127.0.0.1:8000` via `vite.config.js`.

---

## 5. Environment Variable Reference

| Variable Name | Default Value | Allowed Values | Description |
| :--- | :--- | :--- | :--- |
| `APP_NAME` | `"FounderForge AI 2.0"` | String | Application platform title |
| `APP_VERSION` | `"2.0.0"` | String | Semantic version |
| `ENVIRONMENT` | `"development"` | `development`, `staging`, `production`, `test` | Runtime environment tier |
| `DEBUG` | `true` (dev) / `false` (prod) | `true`, `false` | Verbose debug error responses |
| `HOST` | `"127.0.0.1"` | IP / Hostname | HTTP listen interface |
| `PORT` | `8000` | Integer | HTTP listen port |
| `DATABASE_URL` | `"sqlite:///./founderforge.db"` | SQLAlchemy URL | Connection URI (SQLite / PostgreSQL) |
| `DB_POOL_PRE_PING` | `true` | `true`, `false` | Test connection vitality before checkout |
| `SECRET_KEY` | `"change-me-in-production"` | String ($\ge 32$ chars in prod) | JWT cryptographic signing key |
| `TOKEN_MINUTES` | `720` | Integer (minutes) | JWT token lifespan (default 12 hours) |
| `DEMO_MODE` | `true` | `true`, `false` | Fallback to shared demo user if unauthenticated |
| `CORS_ORIGINS` | `http://localhost:5173,...` | Comma-separated URLs | Allowed CORS browser origins |
| `CONNECTOR_TIMEOUT_SECONDS` | `5` | Integer (seconds) | HTTP timeout for external data connectors |
| `CACHE_TTL_HOURS` | `48` | Integer (hours) | Disk cache expiration for external API data |
| `LOG_LEVEL` | `"INFO"` | `DEBUG`, `INFO`, `WARNING`, `ERROR` | Application log verbosity |
| `LOG_FORMAT` | `"TEXT"` | `TEXT`, `JSON` | Log output formatter |

---

## 6. Database Foundation

### Connection Management
- **Centralized Engine:** Initialized in `backend/app/database/connection.py` using `pool_pre_ping=True` to detect dropped connections before executing transactions.
- **SQLite Foreign Key Pragma:** Automatically executes `PRAGMA foreign_keys=ON;` on every new connection via SQLAlchemy event listener (`@event.listens_for(engine, "connect")`).
- **Clean Session Lifecycle:** FastApi dependency `get_db()` yields session and guarantees closure in `finally: db.close()`.
- **Atomic Transaction Helper:** `with transaction(db):` context manager commits on success and performs automatic rollback on exception, eliminating leaked dirty sessions.
- **Schema Management:** `init_db()` is strictly invoked during application lifespan startup; never on arbitrary module imports.
- **Migration Strategy:** The current database uses SQLite (`founderforge.db`) with standard SQLAlchemy types (`Integer`, `String`, `DateTime`, `JSON`). The schema is fully compatible with PostgreSQL. A future PostgreSQL migration requires only updating `DATABASE_URL` and running `Alembic` without altering business logic.

---

## 7. Application Lifecycle

The FastAPI application implements standard lifespan context management (`lifespan` in `app/main.py`):

```mermaid
sequenceDiagram
    participant Host as Process Host
    participant App as FastAPI App
    participant Lifespan as Lifespan Manager
    participant DB as Database Engine
    participant Log as Logging Engine

    Host->>App: Launch Uvicorn Process
    App->>Lifespan: __aenter__()
    Lifespan->>Log: setup_logging(LOG_LEVEL, LOG_FORMAT)
    Lifespan->>App: settings.validate_on_startup()
    Lifespan->>DB: ping_db() -> SELECT 1
    Lifespan->>DB: init_db() -> Create missing tables
    Lifespan-->>App: Yield (Application Serving Requests)
    Host->>App: SIGTERM / SIGINT Shutdown Signal
    App->>Lifespan: __aexit__()
    Lifespan->>DB: close_db() -> engine.dispose()
    Lifespan->>Log: Log shutdown complete
    Lifespan-->>Host: Process Exited Gracefully
```

---

## 8. API Health & Readiness Endpoints

Both top-level and `/api/*` prefixed routes are registered to support direct health probes and frontend reverse proxying:

### 8.1 Liveness Probe (`GET /health` and `GET /api/health`)
- **HTTP Status:** `200 OK`
- **Purpose:** Verifies that the FastAPI process is responsive.
- **Response:**
  ```json
  {
    "status": "ok",
    "app": "FounderForge AI 2.0",
    "version": "2.0.0",
    "platform": "FounderForge AI 2.0",
    "environment": "development"
  }
  ```

### 8.2 Readiness Probe (`GET /ready` and `GET /api/ready`)
- **HTTP Status:** `200 OK` (when ready) or `503 Service Unavailable` (when degraded)
- **Purpose:** Verifies live connectivity to required dependencies before traffic routing.
- **Checked Subsystems:**
  1. **Database:** Executes live `SELECT 1` query via `ping_db()`.
  2. **ML Artifacts:** Checks existence of `industry_classifier.joblib`.
  3. **Cache Storage:** Checks existence and write-accessibility of `CACHE_DIR`.
- **Response:**
  ```json
  {
    "status": "ready",
    "app": "FounderForge AI 2.0",
    "version": "2.0.0",
    "environment": "development",
    "dependencies": {
      "database": { "status": "ok", "backend": "sqlite" },
      "ml_artifacts": { "status": "ok", "classifier_present": true },
      "cache_storage": { "status": "ok", "path": "ml/data/cache" }
    }
  }
  ```

---

## 9. Logging & Observability

- **Context-Aware Correlation IDs:** `CorrelationIdMiddleware` extracts incoming `X-Request-ID` or generates a UUID4, binding it to a Python `contextvars.ContextVar`. Every log message and API response header automatically includes `[req:<id>]`.
- **Sensitive Data Masking:** `SensitiveDataFilter` automatically scrubs authorization tokens, passwords, API keys, and secret parameters from all log messages.
- **Production Formatting:** Supports human-readable timestamped formatting in development and structured JSON formatting (`LOG_FORMAT=JSON`) for production log aggregation systems (Datadog, CloudWatch, Loki).
- **Access Logging:** `RequestLoggingMiddleware` logs HTTP method, path, status code, and latency in milliseconds while silently bypassing noisy health probes.

---

## 10. Development vs Production Configuration

| Parameter | Development | Production |
| :--- | :--- | :--- |
| `ENVIRONMENT` | `development` | `production` |
| `DEBUG` | `true` | `false` (enforced at startup) |
| `SECRET_KEY` | Safe default permitted with warning | Strictly required $\ge 32$ chars (fails fast if default) |
| `DATABASE_URL` | SQLite file (`./founderforge.db`) | PostgreSQL recommended for multi-worker concurrency |
| `API Docs` (`/docs`, `/redoc`) | Enabled | Disabled for security |
| `Error Responses` | Includes exception string for debugging | Generic error message with reference `request_id` |

---

## 11. Known Architecture Limitations & Roadmap

1. **SQLite Concurrency in Multi-Worker Setups:** SQLite handles single-process concurrency via WAL mode and `check_same_thread=False`. In multi-process production deployments (e.g. 4+ Uvicorn workers), migrating to PostgreSQL via the documented `DATABASE_URL` is recommended.
2. **Outcome Model Gating:** The historical venture success prediction model (`predict_success()`) remains intentionally disabled (`SAFELY_GATED`) due to target-leakage discovered in synthetic training generators. Feasibility scoring continues to rely on the explainable 12-factor deterministic rules engine.
3. **Business Model Classifier:** The multi-label ML business model classifier remains strictly advisory and labeled **`EXPERIMENTAL`** (69.4% Macro F1 on independent benchmark). The deterministic keyword/taxonomy matching in `classification_engine.py` remains the authoritative classifier.
