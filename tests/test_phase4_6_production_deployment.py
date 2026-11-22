"""FounderForge AI 2.0 — Phase 4.6 Production Deployment & Observability Test Suite.

Verifies:
- Prometheus metrics exposition (/metrics, /api/metrics) and path normalization
- Health, readiness, and liveness probe sanitization (zero internal path disclosure)
- Production and staging startup configuration validation and security gates
- Database backup creation, retention cleanup, and single-backup preservation guard
- Isolated database restoration verification
- Dockerfile, docker-compose, and Nginx reverse proxy configuration validity
- Grafana dashboard JSON schema validity
"""
import json
from pathlib import Path
import sqlite3
import tempfile
import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.metrics import MetricsRegistry, normalize_metric_path
from app.database.backup import create_sqlite_backup, cleanup_old_backups, restore_sqlite_backup
from app.main import app

client = TestClient(app)


# -----------------------------------------------------------------------------
# 1. Prometheus Metrics & Normalization Tests
# -----------------------------------------------------------------------------

def test_metrics_endpoints_available():
    """Verify that /metrics and /api/metrics return standard Prometheus text format."""
    for path in ["/metrics", "/api/metrics"]:
        response = client.get(path)
        assert response.status_code == 200
        assert "text/plain" in response.headers["content-type"]
        body = response.text
        assert "founderforge_http_requests_total" in body
        assert "founderforge_db_connectivity" in body
        assert "founderforge_background_tasks_pending" in body


def test_metric_path_normalization():
    """Verify that path normalization collapses dynamic entity IDs to prevent high cardinality."""
    assert normalize_metric_path("/api/ideas/42") == "/api/ideas/{id}"
    assert normalize_metric_path("/api/ideas/999/validate") == "/api/ideas/{id}/validate"
    assert normalize_metric_path("/api/reports/108") == "/api/reports/{id}"
    assert normalize_metric_path("/api/tasks/task-9c3f12b0-8f92-4a11") == "/api/tasks/{task_id}"
    assert normalize_metric_path("/health") == "/health"
    assert normalize_metric_path("/metrics") == "/metrics"


def test_metrics_registry_record_request():
    """Verify that the MetricsRegistry accurately increments counters and latencies."""
    registry = MetricsRegistry()
    registry.record_http_request("GET", "/api/ideas", 200, 0.045)
    registry.record_http_request("POST", "/api/ideas/1", 201, 0.120)
    registry.record_http_request("GET", "/api/ideas/999", 404, 0.010)

    text = registry.generate_prometheus_text()
    assert 'founderforge_http_requests_total{method="GET",path="/api/ideas",status="200"} 1' in text
    assert 'founderforge_http_requests_total{method="POST",path="/api/ideas/{id}",status="201"} 1' in text
    assert 'founderforge_http_requests_total{method="GET",path="/api/ideas/{id}",status="404"} 1' in text


# -----------------------------------------------------------------------------
# 2. Health & Readiness Probe Sanitization Tests
# -----------------------------------------------------------------------------

def test_health_probe_liveness():
    """Verify that /health and /api/health return basic 200 OK liveness without querying external services."""
    for path in ["/health", "/api/health"]:
        response = client.get(path)
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "app" in data
        assert "version" in data


def test_readiness_probe_sanitization():
    """Verify that /ready and /api/ready return sanitized responses with zero host path disclosure."""
    for path in ["/ready", "/api/ready"]:
        response = client.get(path)
        assert response.status_code in (200, 503)
        data = response.json()
        assert "dependencies" in data
        deps = data["dependencies"]
        assert "database" in deps
        assert "ml_artifacts" in deps
        assert "cache_storage" in deps
        assert "background_workers" in deps

        # Path Sanitization Check: Ensure host filesystem paths are never leaked
        raw_json = json.dumps(data)
        assert "C:\\" not in raw_json
        assert "/Users/" not in raw_json
        assert "/home/" not in raw_json
        assert deps["cache_storage"].get("storage_type") == "filesystem"
        assert "path" not in deps["cache_storage"]


# -----------------------------------------------------------------------------
# 3. Environment & Startup Configuration Validation Tests
# -----------------------------------------------------------------------------

def test_config_production_validation_rejects_default_secret():
    """Verify that production startup rejects the default placeholder SECRET_KEY."""
    prod_settings = Settings()
    prod_settings.ENVIRONMENT = "production"
    prod_settings.SECRET_KEY = "change-me-in-production"

    with pytest.raises(ValueError, match="SECRET_KEY must be changed from default in production"):
        prod_settings.validate_on_startup()


def test_config_production_validation_rejects_short_secret():
    """Verify that production startup rejects a SECRET_KEY shorter than 32 characters."""
    prod_settings = Settings()
    prod_settings.ENVIRONMENT = "production"
    prod_settings.SECRET_KEY = "short-key-12345"

    with pytest.raises(ValueError, match="SECRET_KEY must be at least 32 characters"):
        prod_settings.validate_on_startup()


def test_config_production_validation_rejects_wildcard_cors():
    """Verify that production startup strictly rejects wildcard '*' CORS origins."""
    prod_settings = Settings()
    prod_settings.ENVIRONMENT = "production"
    prod_settings.SECRET_KEY = "a-very-secure-random-secret-key-min-32-chars-long"
    prod_settings.CORS_ORIGINS = ["*"]

    with pytest.raises(ValueError, match="Wildcard '\\*' CORS origin is forbidden in production"):
        prod_settings.validate_on_startup()


def test_config_staging_validation():
    """Verify that staging environment also enforces 32-char secret key and non-wildcard CORS."""
    staging_settings = Settings()
    staging_settings.ENVIRONMENT = "staging"
    staging_settings.SECRET_KEY = "change-me-in-production"

    with pytest.raises(ValueError, match="SECRET_KEY must be changed from default in staging"):
        staging_settings.validate_on_startup()


def test_config_development_allows_defaults():
    """Verify that development environment permits default keys for local convenience."""
    dev_settings = Settings()
    dev_settings.ENVIRONMENT = "development"
    dev_settings.SECRET_KEY = "change-me-in-production"

    warnings = dev_settings.validate_on_startup()
    assert isinstance(warnings, list)


# -----------------------------------------------------------------------------
# 4. Database Backup, Retention & Restoration Tests
# -----------------------------------------------------------------------------

def test_backup_and_isolated_restoration():
    """Verify atomic SQLite backup, integrity check, and restoration to an isolated database."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        db_file = tmp_path / "source.db"
        backup_dir = tmp_path / "backups"
        backup_dir.mkdir()

        # Initialize source SQLite DB
        conn = sqlite3.connect(db_file)
        conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT, active BOOLEAN);")
        conn.execute("INSERT INTO users VALUES (1, 'founder@example.com', 1);")
        conn.commit()
        conn.close()

        # Execute backup
        backup_meta = create_sqlite_backup(db_file, backup_dir)
        backup_path = Path(backup_meta["backup_path"])
        assert backup_path.exists()
        assert len(backup_meta["sha256"]) == 64

        # Restore into a separate target database
        restore_target = tmp_path / "restored.db"
        result = restore_sqlite_backup(backup_path, restore_target, require_integrity_check=True)
        assert result["is_successful"] is True
        assert result["status"] == "restored"
        assert restore_target.exists()

        # Verify data in restored database
        r_conn = sqlite3.connect(restore_target)
        cursor = r_conn.cursor()
        cursor.execute("SELECT email, active FROM users WHERE id = 1;")
        row = cursor.fetchone()
        assert row == ("founder@example.com", 1)
        r_conn.close()


def test_backup_retention_cleanup_and_preservation_guard():
    """Verify that backup retention safely purges old backups while preserving at least one."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        backup_dir = tmp_path / "backups"
        backup_dir.mkdir()

        # Create 4 synthetic backups with metadata
        created_files = []
        for i in range(1, 5):
            b_file = backup_dir / f"founderforge_backup_2026112{i}_120000.db"
            m_file = backup_dir / f"founderforge_backup_2026112{i}_120000.db.meta.json"
            b_file.write_text(f"backup content {i}")
            m_file.write_text(f'{{"backup_index": {i}}}')
            created_files.append((b_file, m_file))

        # Non-backup file that should never be deleted
        keep_file = backup_dir / "notes.txt"
        keep_file.write_text("critical notes")

        # Clean up keeping 2 newest
        deleted = cleanup_old_backups(backup_dir, retain_count=2)
        assert deleted["deleted_count"] == 2
        assert deleted["preserved_count"] == 2

        remaining_dbs = list(backup_dir.glob("*.db"))
        assert len(remaining_dbs) == 2
        assert keep_file.exists()

        # Test Preservation Guard: requesting retain_count=0 must still preserve 1 backup
        deleted_second = cleanup_old_backups(backup_dir, retain_count=0)
        assert deleted_second["deleted_count"] == 1
        assert deleted_second["preserved_count"] == 1
        final_dbs = list(backup_dir.glob("*.db"))
        assert len(final_dbs) == 1  # Never deletes the single remaining valid backup!


# -----------------------------------------------------------------------------
# 5. Containerization & Operational Configuration File Tests
# -----------------------------------------------------------------------------

def test_deployment_configuration_files_exist():
    """Verify presence and validity of Phase 4.6 production deployment artifacts."""
    root = Path(__file__).resolve().parent.parent

    # Dockerfile
    dockerfile = root / "Dockerfile"
    assert dockerfile.exists()
    content = dockerfile.read_text(encoding="utf-8")
    assert "node:20-alpine AS frontend-builder" in content
    assert "python:3.12-slim AS backend" in content
    assert "nginx:alpine AS web" in content
    assert "USER appuser" in content
    assert "HEALTHCHECK" in content

    # .dockerignore
    dockerignore = root / ".dockerignore"
    assert dockerignore.exists()
    d_content = dockerignore.read_text(encoding="utf-8")
    assert ".env" in d_content
    assert "*.db" in d_content
    assert "node_modules/" in d_content

    # docker-compose.yml
    compose_file = root / "docker-compose.yml"
    assert compose_file.exists()
    c_content = compose_file.read_text(encoding="utf-8")
    assert "founderforge-backend" in c_content
    assert "founderforge-web" in c_content

    # nginx.conf
    nginx_conf = root / "nginx" / "nginx.conf"
    assert nginx_conf.exists()
    n_content = nginx_conf.read_text(encoding="utf-8")
    assert "try_files $uri $uri/ /index.html;" in n_content
    assert "proxy_pass http://backend_api;" in n_content
    assert "X-Frame-Options \"DENY\"" in n_content

    # Grafana Dashboard JSON
    dashboard_path = root / "monitoring" / "grafana_dashboard.json"
    assert dashboard_path.exists()
    with open(dashboard_path, "r", encoding="utf-8") as f:
        dashboard = json.load(f)
        assert dashboard["title"] == "FounderForge AI 2.0 — Production Observability"
        assert len(dashboard["panels"]) >= 6

    # Operational Runbook
    runbook_path = root / "docs" / "PRODUCTION_DEPLOYMENT_PHASE4_6.md"
    assert runbook_path.exists()
    r_content = runbook_path.read_text(encoding="utf-8")
    assert "## 1. Deployment Architecture" in r_content
    assert "## 12. Database Disaster Recovery" in r_content
