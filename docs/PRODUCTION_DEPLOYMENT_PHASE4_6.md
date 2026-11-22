# FounderForge AI 2.0 — Production Deployment & Operational Runbook
## Phase 4.6: Production Deployment, Monitoring, Observability & Operational Readiness

---

## 1. Deployment Architecture

FounderForge AI 2.0 employs a decoupled two-tier production architecture:
1. **Edge / Web Tier (Nginx Reverse Proxy)**:
   - Terminates public HTTP/HTTPS traffic.
   - Enforces security headers (`X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Content-Security-Policy`).
   - Serves static pre-compiled React 18 SPA bundles (`frontend/dist`) with immutable 1-year caching for `/assets/`.
   - Handles SPA client-side routing fallback via `try_files $uri $uri/ /index.html;`.
   - Reverse-proxies `/api/`, `/health`, `/ready`, and `/metrics` to the backend application pool with keepalive connections and request correlation headers (`X-Request-ID`).
2. **Application Tier (FastAPI Backend)**:
   - Python 3.12 asynchronous WSGI/ASGI service executed via Uvicorn.
   - Runs as an unprivileged system user (`appuser`, UID 10001) in containerized environments.
   - Strictly isolated SQLite database with Write-Ahead Logging (`WAL` mode) and PRAGMA foreign key constraints, or managed PostgreSQL 16.
   - Bounded in-process asynchronous task manager (`task_manager`) with graceful shutdown draining.
   - Prometheus metrics exposition at `/metrics` and `/api/metrics`.

```
[ Internet / Clients ]
         │
         ▼ (HTTP/HTTPS)
┌───────────────────────────────────────────────┐
│              Nginx Reverse Proxy              │
│  - Static Asset Caching (/assets/)            │
│  - SPA Fallback Routing (/ -> index.html)     │
│  - Security Headers & Request Correlation     │
└───────────────┬───────────────────────────────┘
                │
                ├────────────────────────────────────────┐
                ▼ (/health, /ready, /metrics)            ▼ (/api/*)
┌───────────────────────────────────────────────────────────────┐
│               FastAPI Backend Application                     │
│  - Lifespan Startup Validation & Shutdown Draining            │
│  - PBKDF2 Auth & Tenant Isolation                             │
│  - In-Process FormulaEngine Financial Analytics               │
│  - Prometheus Metrics Exporter & Structured JSON Logging      │
└───────────────┬───────────────────────────────┬───────────────┘
                │                               │
                ▼                               ▼
┌───────────────────────────────┐ ┌─────────────────────────────┐
│   SQLite Database (WAL Mode)  │ │   Deterministic Fallback    │
│   (founderforge.db)           │ │   & Scikit-Learn Classifiers│
└───────────────────────────────┘ └─────────────────────────────┘
```

---

## 2. Required Runtime Versions

| Component | Target Version | Supported Range | Verification Command |
| :--- | :--- | :--- | :--- |
| **Python** | 3.12.x | 3.11.x – 3.12.x | `python --version` |
| **Node.js** | 20.x LTS | 18.x LTS – 20.x LTS | `node --version` |
| **npm** | 10.x | 9.x – 10.x | `npm --version` |
| **Docker** | 25.x+ | 24.x+ | `docker --version` |
| **Docker Compose** | 2.24+ | 2.20+ | `docker compose version` |
| **Nginx** | 1.25+ (alpine) | 1.20+ | `nginx -v` |
| **SQLite** | 3.42+ | 3.35+ | `sqlite3 --version` |

---

## 3. Environment Variables & Secret Inventory

| Variable Name | Required | Tier Default | Sensitive | Description & Production Policy |
| :--- | :---: | :--- | :---: | :--- |
| `ENVIRONMENT` | Yes | `development` | No | Target runtime environment (`development`, `staging`, `production`). |
| `SECRET_KEY` | Yes | `change-me-...` | **YES** | HMAC signing secret for JWT access tokens. Must be >= 32 characters in staging/prod. Default string is strictly rejected. |
| `DATABASE_URL` | Yes | `sqlite:///./founderforge.db` | **YES** | SQLAlchemy database connection URI. In container: `sqlite:////app/data/founderforge.db`. |
| `CORS_ORIGINS` | Yes | `http://localhost:5173,...` | No | Comma-delimited list of allowed CORS origins. Wildcard `*` is strictly forbidden in staging/production. |
| `DEBUG` | No | `false` | No | FastAPI debug mode. Automatically forced to `false` in production. |
| `DEMO_MODE` | No | `false` | No | Allows unauthenticated mock demo logins. Must be `false` in production. |
| `LOG_LEVEL` | No | `INFO` | No | Logging verbosity (`DEBUG`, `INFO`, `WARNING`, `ERROR`). Set to `INFO` in production. |
| `LOG_FORMAT` | No | `TEXT` | No | Formatter output (`TEXT` for local terminal, `JSON` for production log aggregators). |
| `CONNECTOR_TIMEOUT_SECONDS` | No | `5` | No | External API HTTP socket timeout limit. |
| `CONNECTOR_MAX_RETRIES` | No | `1` | No | Maximum retry attempts for external connectors. |
| `MAX_REQUEST_BODY_BYTES` | No | `5242880` | No | Hard limit on incoming request bodies (5 MB default). |
| `IDEMPOTENCY_TTL_SECONDS` | No | `3600` | No | In-memory idempotency cache expiration window (1 hour default). |
| `DEFAULT_PAGE_SIZE` | No | `50` | No | Default pagination size for paginated endpoints. |
| `MAX_PAGE_SIZE` | No | `100` | No | Hard upper bound on pagination requests. |
| `BACKUP_DIR` | No | `./backend/backups` | No | Host or container directory for automated verified database snapshots. |
| `ML_ARTIFACTS_DIR` | No | `./ml/artifacts` | No | Directory containing trained model artifacts. Falls back cleanly to deterministic taxonomy matching if absent. |
| `ENABLE_EXPERIMENTAL_BM_CLASSIFIER` | No | `true` | No | Feature flag controlling experimental Business Model Classifier. |
| `ML_OUTCOME_PREDICTION_ENABLED` | N/A | `false` (Fixed) | No | **PERMANENTLY DISABLED**. Startup-success prediction is locked to False by project policy to prevent target leakage. |

---

## 4. Secret Provisioning & Key Management

### Production Secret Generation
Never commit or hardcode production secrets. Generate cryptographically random keys using Python's `secrets` module:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

### Supplying Secrets in Production
1. **Container / Kubernetes**: Inject via Kubernetes `Secret` mapped to environment variables or Docker Secrets.
2. **Cloud Orchestrators (AWS ECS, GCP Cloud Run, Azure Container Apps)**: Provision via AWS Secrets Manager, GCP Secret Manager, or Azure Key Vault injected at container launch.
3. **Dedicated Virtual Machines (Systemd)**: Mount restricted environment file at `/etc/founderforge/production.env` with permissions `chmod 600` owned by `founderforge` user.

---

## 5. Local Production-Like Startup Procedure

To test production configurations locally without Docker:

```bash
# 1. Activate virtual environment
cd FounderForge-AI
source .venv/bin/activate  # On Windows: .\.venv\Scripts\Activate.ps1

# 2. Build React frontend production distribution
cd frontend
npm ci
npm run build
cd ..

# 3. Verify Alembic schema migration is at HEAD
alembic current
alembic upgrade head

# 4. Launch FastAPI backend in production configuration
export ENVIRONMENT=production
export LOG_FORMAT=JSON
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
export CORS_ORIGINS="http://localhost:8000"
export DEMO_MODE=false

cd backend
uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1
```

---

## 6. Docker Container Build & Multi-Stage Deployment

### Build Images
The production `Dockerfile` contains three optimized stages:
1. `frontend-builder`: Builds React SPA assets with Node 20.
2. `backend`: Minimal Python 3.12 runtime with unprivileged `appuser`.
3. `web`: Alpine Nginx container serving compiled assets and proxying requests.

```bash
# Build production backend image
docker build --target backend -t founderforge-backend:latest .

# Build production Nginx web image
docker build --target web -t founderforge-web:latest .
```

### Orchestrating with Docker Compose
```bash
# 1. Create production environment file (.env) with generated secret key
cp .env.example .env
# Edit .env and supply generated SECRET_KEY

# 2. Start production stack (Nginx + FastAPI Backend)
docker compose up -d web backend

# 3. Verify container health status
docker compose ps
```

---

## 7. Database Migration & Integrity Procedures

### Migration Execution
Alembic migrations must be executed explicitly prior to starting application processes:

```bash
# Check current migration revision
alembic current

# Run migrations to head
alembic upgrade head
```

### Schema Integrity Verification
Before taking traffic, verify that:
1. SQLite WAL mode is active: `PRAGMA journal_mode;` returns `wal`.
2. Foreign key constraints are enforced: `PRAGMA foreign_keys;` returns `1`.
3. Schema integrity passes: `PRAGMA integrity_check;` returns `ok`.

---

## 8. Health, Readiness & Liveness Probes

FounderForge AI 2.0 provides four dedicated system probe endpoints:

| Endpoint | Target Probe | HTTP Status Code | Behavior |
| :--- | :--- | :---: | :--- |
| `/health` | Kubernetes Liveness | `200 OK` | Fast in-memory process check. Zero external network or database queries. |
| `/ready` | Kubernetes Readiness | `200 OK` / `503 Unavailable` | Validates DB connectivity, cache directory, and worker state. Degraded ML status returns `200 OK` with notice. |
| `/api/health` | Legacy / Ingress Liveness | `200 OK` | Identical to `/health` for ingress compatibility. |
| `/api/ready` | Legacy / Ingress Readiness | `200 OK` / `503 Unavailable` | Identical to `/ready` for ingress compatibility. |

> [!IMPORTANT]
> Probes are strictly sanitized to never disclose internal filesystem paths, credentials, or internal network topology.

---

## 9. Prometheus Metrics & Observability Configuration

Metrics are exposed at `/metrics` and `/api/metrics` in standard Prometheus text format (`v0.0.4`).

### Exported Telemetry Gauges and Counters
- `founderforge_requests_total{method, path, status}`: Request count partitioned by HTTP method, normalized endpoint path, and status code.
- `founderforge_request_duration_seconds{method, path}`: Latency histogram for request profiling.
- `founderforge_db_connected`: Instantaneous gauge (1 = connected, 0 = unreachable).
- `founderforge_active_background_tasks`: Instantaneous count of background tasks in progress.
- `founderforge_connector_requests_total{connector, status}`: Outbound connector calls and response statuses.
- `founderforge_connector_duration_seconds{connector}`: Outbound connector latency histograms.
- `founderforge_cache_hits_total` & `founderforge_cache_misses_total`: Multi-tier cache efficiency counters.

### Prometheus Scrape Configuration
Add to `prometheus.yml`:
```yaml
scrape_configs:
  - job_name: "founderforge"
    scrape_interval: 15s
    metrics_path: "/metrics"
    static_configs:
      - targets: ["founderforge-backend:8000"]
```

### Grafana Dashboard
Import the production dashboard configuration from:
`monitoring/grafana_dashboard.json`

---

## 10. Operational Logging & Troubleshooting

### JSON Log Output (Production)
In production (`LOG_FORMAT=JSON`), every log record is structured JSON containing:
```json
{
  "timestamp": "2026-11-22T09:15:30.123456Z",
  "level": "INFO",
  "name": "founderforge.access",
  "message": "GET /api/ideas/1 -> 200 (12.4ms)",
  "correlation_id": "req-9c3f12b0-8f92-4a11-b0e7-3f309a9042b1",
  "path": "/api/ideas/1",
  "method": "GET",
  "status_code": 200,
  "duration_ms": 12.4
}
```

### Sensitive Data Scrubber
The centralized logger automatically scrubs sensitive parameters matching `password`, `token`, `secret`, `authorization`, `cookie`, and `api_key`.

---

## 11. Automated Backup Schedules & Retention Policies

Database snapshots are executed using `backend/app/database/backup.py`:
- SQLite VACUUM INTO atomic snapshot.
- SHA-256 cryptographic checksum calculation.
- Sidecar metadata persistence (`<backup>.meta.json`).
- PRAGMA foreign_key_check and integrity_check verification.

### Retention Policy
The retention manager `cleanup_old_backups(backup_dir, retain_count=5)` automatically removes expired backups while enforcing:
- **Preservation Guard**: Retains at least 1 verified backup under all circumstances, even if `retain_count` is set to 0.
- Safely unlinks metadata sidecar files alongside verified database files.

---

## 12. Database Disaster Recovery & Restoration Verification

To restore a database backup:

```bash
# 1. Locate the latest verified backup
ls -lt backend/backups/*.db | head -n 1

# 2. Stop the application backend
docker compose stop backend

# 3. Perform restoration using isolated restoration routine
python -c "
from backend.app.database.backup import restore_sqlite_backup
success = restore_sqlite_backup(
    backup_path='backend/backups/founderforge_backup_20261122_120000.db',
    target_path='founderforge.db',
    verify_checksum=True
)
print('Restoration status:', success)
"

# 4. Restart backend
docker compose start backend
```

---

## 13. Application Rollback Procedure

### Code / Container Rollback
If a newly deployed application container introduces regressions:
1. Re-tag or point `docker compose` to previous stable container tag:
   ```bash
   docker compose stop backend web
   docker compose up -d --no-build
   ```
2. Verify readiness:
   ```bash
   curl -f http://localhost:8000/ready
   ```

### Database Rollback Consideration
> [!CAUTION]
> Never automatically downgrade database schemas during an application rollback. Database schema rollbacks must be performed explicitly after taking a manual snapshot:
> `alembic downgrade <previous_revision_id>`

---

## 14. Database Recovery Limitations & RPO/RTO Boundaries

| Metric | Target Boundary | Operational Detail |
| :--- | :--- | :--- |
| **Recovery Point Objective (RPO)** | 6 Hours | Bounded by the scheduled SQLite backup frequency. In high-frequency transactional environments, WAL archiving or PostgreSQL streaming replication is required to achieve < 5-minute RPO. |
| **Recovery Time Objective (RTO)** | < 15 Minutes | Involves stopping backend container, executing SHA-256 verified restore, and restarting Uvicorn worker. |
| **Storage Engine Boundary** | Single-Node SQLite | Concurrent multi-process write scaling is limited by SQLite single-writer lock. For multi-node autoscaling clusters, migration to managed PostgreSQL is required. |

---

## 15. Operational Incident Response Runbooks

### Incident 1: 503 Service Unavailable on `/ready`
1. Check backend readiness dependencies:
   ```bash
   curl -s http://localhost:8000/ready | jq .
   ```
2. If `database.status == "unreachable"`:
   - Check file permissions on `founderforge.db`.
   - Verify SQLite database lock: ensure no stale processes hold exclusive write locks.
3. If `cache_storage.status == "missing_directory"`:
   - Verify `ml/data/cache` exists and is writable by `appuser`.

### Incident 2: High Memory or Blocked Workers
1. Inspect Prometheus active tasks:
   ```bash
   curl -s http://localhost:8000/metrics | grep founderforge_active_background_tasks
   ```
2. If queue is saturated (> 100 tasks):
   - Graceful worker pool drain will shed overload. Restart backend container cleanly:
     `docker compose restart backend`

---

## 16. Known Deployment Limitations & Production Evolution

1. **SQLite Concurrent Writer Limit**: While WAL mode allows unlimited concurrent readers, writes remain sequential. For clusters with > 20 concurrent report generations/sec, migrate to PostgreSQL.
2. **In-Process Background Tasks**: Task queue operates in-memory (`asyncio.Queue` / `ThreadPoolExecutor`). Server restarts will drop unfinished background jobs. For distributed multi-worker architectures, migrate to Redis + Celery / ARQ.
3. **ML Classifier Artifact Fallback**: When Scikit-learn `.joblib` model artifacts are missing, the system automatically falls back to deterministic rule-based taxonomy classification, ensuring 100% operational uptime at the cost of statistical ML confidence scores.
