"""Centralized Configuration Management for FounderForge AI 2.0.

Provides:
- Environment variable-based configuration with typed validation
- Safe development defaults and explicit environment tiers (development, staging, production)
- Secret masking for logs and diagnostics
- Centralized connector timeouts, cache settings, CORS origins, and feature flags
- Startup configuration validation
"""
import os
from pathlib import Path
from typing import Any, Literal

try:
    from dotenv import load_dotenv
    # Load .env from backend directory or project root if present
    _backend_dir = Path(__file__).resolve().parents[2]
    _root_dir = _backend_dir.parent
    if (_backend_dir / ".env").exists():
        load_dotenv(_backend_dir / ".env")
    elif (_root_dir / ".env").exists():
        load_dotenv(_root_dir / ".env")
except ImportError:
    pass


EnvironmentType = Literal["development", "staging", "production", "test"]

_project_root = Path(__file__).resolve().parents[3]


def _resolve_database_url(raw_url: str, root_dir: Path) -> str:
    """Ensures relative SQLite paths always resolve unambiguously to project ROOT."""
    if raw_url.startswith("sqlite:///./") or (raw_url.startswith("sqlite:///") and not raw_url.startswith("sqlite:////")):
        rel = raw_url[len("sqlite:///"):]
        if rel.startswith("./"):
            rel = rel[2:]
        p = Path(rel)
        if not p.is_absolute():
            return f"sqlite:///{(root_dir / p).resolve().as_posix()}"
    return raw_url


class Settings:
    """Centralized application configuration with safe defaults and validation."""

    # Project Paths
    BACKEND_DIR: Path = Path(__file__).resolve().parents[2]
    ROOT: Path = _project_root

    # Application Identity
    APP_NAME: str = os.getenv("APP_NAME", "FounderForge AI 2.0")
    APP_VERSION: str = os.getenv("APP_VERSION", "2.0.0")
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development").lower()
    API_PREFIX: str = os.getenv("API_PREFIX", "/api")
    HOST: str = os.getenv("HOST", "127.0.0.1")
    PORT: int = int(os.getenv("PORT", "8000"))

    # Debug Flag (Strictly disabled by default in production)
    _default_debug = "false" if os.getenv("ENVIRONMENT", "development").lower() == "production" else "true"
    DEBUG: bool = os.getenv("DEBUG", _default_debug).lower() in ("true", "1", "yes")

    # Database Configuration & Reliability (Phase 4.3)
    DATABASE_URL: str = _resolve_database_url(
        os.getenv("DATABASE_URL", "sqlite:///./founderforge.db"),
        _project_root,
    )
    DB_POOL_PRE_PING: bool = os.getenv("DB_POOL_PRE_PING", "true").lower() in ("true", "1", "yes")
    DB_ECHO: bool = os.getenv("DB_ECHO", "false").lower() in ("true", "1", "yes")
    DB_TIMEOUT_SECONDS: float = float(os.getenv("DB_TIMEOUT_SECONDS", "10.0"))
    DB_WAL_MODE: bool = os.getenv("DB_WAL_MODE", "true").lower() in ("true", "1", "yes")
    DB_SYNCHRONOUS: str = os.getenv("DB_SYNCHRONOUS", "NORMAL").upper()
    BACKUP_DIR: Path = Path(os.getenv("BACKUP_DIR", ROOT / "backend" / "backups"))

    # Security & Authentication
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-me-in-production")
    TOKEN_MINUTES: int = int(os.getenv("TOKEN_MINUTES", "720"))
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")

    # Demo Mode (When true, requests without a token run as a shared demo user)
    DEMO_MODE: bool = os.getenv("DEMO_MODE", "true").lower() in ("true", "1", "yes")

    # CORS Settings
    CORS_ORIGINS: list[str] = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://127.0.0.1:5174,http://localhost:3000,http://127.0.0.1:3000",
        ).split(",")
        if origin.strip()
    ]
    CORS_ORIGIN_REGEX: str = os.getenv(
        "CORS_ORIGIN_REGEX",
        r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    )

    # External Data Connectors & API Reliability (Phase 4.4)
    CONNECTOR_TIMEOUT_SECONDS: int = int(os.getenv("CONNECTOR_TIMEOUT_SECONDS", "5"))
    CONNECTOR_MAX_RETRIES: int = int(os.getenv("CONNECTOR_MAX_RETRIES", "1"))
    MAX_REQUEST_BODY_BYTES: int = int(os.getenv("MAX_REQUEST_BODY_BYTES", "5242880"))  # 5 MB max payload
    IDEMPOTENCY_TTL_SECONDS: int = int(os.getenv("IDEMPOTENCY_TTL_SECONDS", "3600"))  # 1 hour
    DEFAULT_PAGE_SIZE: int = int(os.getenv("DEFAULT_PAGE_SIZE", "50"))
    MAX_PAGE_SIZE: int = int(os.getenv("MAX_PAGE_SIZE", "100"))

    # Cache & File Storage
    CACHE_TTL_HOURS: int = int(os.getenv("CACHE_TTL_HOURS", "48"))
    CACHE_DIR: Path = Path(os.getenv("CACHE_DIR", ROOT / "ml" / "data" / "cache"))
    REPORT_OUTPUT_DIR: Path = Path(os.getenv("REPORT_OUTPUT_DIR", ROOT / "reports"))

    # Logging Configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").upper()
    LOG_FORMAT: str = os.getenv("LOG_FORMAT", "TEXT").upper()  # "TEXT" or "JSON"

    # Machine Learning & Feature Flags
    ML_ARTIFACTS_DIR: Path = Path(os.getenv("ML_ARTIFACTS_DIR", ROOT / "ml" / "artifacts"))
    ENABLE_EXPERIMENTAL_BM_CLASSIFIER: bool = os.getenv(
        "ENABLE_EXPERIMENTAL_BM_CLASSIFIER", "true"
    ).lower() in ("true", "1", "yes")

    # Target leakage safeguard: Permanently disabled by policy
    ML_OUTCOME_PREDICTION_ENABLED: bool = False

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"

    @property
    def is_staging(self) -> bool:
        return self.ENVIRONMENT == "staging"

    @property
    def is_development(self) -> bool:
        return self.ENVIRONMENT == "development"

    def validate_on_startup(self) -> list[str]:
        """Validates configuration at startup and returns a list of warnings or issues.
        Raises ValueError in production or staging if critical security parameters are unsafe.
        """
        warnings = []

        # Security parameter validation
        if self.ALGORITHM not in ["HS256", "HS384", "HS512"]:
            raise ValueError(f"CRITICAL: Unsupported or insecure signing ALGORITHM: '{self.ALGORITHM}'. Must be an approved HMAC-SHA algorithm.")

        if self.TOKEN_MINUTES <= 0:
            raise ValueError("CRITICAL: TOKEN_MINUTES must be greater than 0.")

        # Staging & Production security validation
        if self.is_production or self.is_staging:
            if self.SECRET_KEY == "change-me-in-production":
                raise ValueError(f"CRITICAL: SECRET_KEY must be changed from default in {self.ENVIRONMENT}!")
            if len(self.SECRET_KEY) < 32:
                raise ValueError(f"CRITICAL: SECRET_KEY must be at least 32 characters in {self.ENVIRONMENT}!")
            if any(o == "*" for o in self.CORS_ORIGINS):
                raise ValueError(f"CRITICAL: Wildcard '*' CORS origin is forbidden in {self.ENVIRONMENT} with credentials enabled!")
            if self.is_production:
                if self.DEBUG:
                    warnings.append("WARNING: DEBUG mode is enabled in production! Disabling for safety.")
                    self.DEBUG = False
                if self.DEMO_MODE:
                    warnings.append("WARNING: DEMO_MODE is enabled in production! Set DEMO_MODE=false for strict multi-user security.")
                if self.DATABASE_URL.startswith("sqlite"):
                    warnings.append("NOTICE: SQLite is configured in production. For multi-worker concurrency, PostgreSQL is recommended.")

        # Ensure essential directories exist
        try:
            self.CACHE_DIR.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            warnings.append(f"Could not create cache directory {self.CACHE_DIR}: {e}")

        try:
            self.REPORT_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            warnings.append(f"Could not create reports directory {self.REPORT_OUTPUT_DIR}: {e}")

        try:
            self.BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            warnings.append(f"Could not create backup directory {self.BACKUP_DIR}: {e}")

        # Check ML artifacts
        if not self.ML_ARTIFACTS_DIR.exists():
            warnings.append(f"ML artifacts directory not found at {self.ML_ARTIFACTS_DIR}")

        return warnings

    def get_sanitized_config(self) -> dict[str, Any]:
        """Returns configuration values with secrets masked for safe logging and diagnostics."""
        return {
            "app_name": self.APP_NAME,
            "app_version": self.APP_VERSION,
            "environment": self.ENVIRONMENT,
            "debug": self.DEBUG,
            "api_prefix": self.API_PREFIX,
            "database_url_scheme": self.DATABASE_URL.split("://")[0] if "://" in self.DATABASE_URL else "unknown",
            "db_pool_pre_ping": self.DB_POOL_PRE_PING,
            "db_timeout_seconds": self.DB_TIMEOUT_SECONDS,
            "db_wal_mode": self.DB_WAL_MODE,
            "backup_dir": str(self.BACKUP_DIR),
            "secret_key": "***MASKED***" if self.SECRET_KEY else "NOT_SET",
            "token_minutes": self.TOKEN_MINUTES,
            "algorithm": self.ALGORITHM,
            "demo_mode": self.DEMO_MODE,
            "cors_origins_count": len(self.CORS_ORIGINS),
            "connector_timeout_seconds": self.CONNECTOR_TIMEOUT_SECONDS,
            "connector_max_retries": self.CONNECTOR_MAX_RETRIES,
            "max_request_body_bytes": self.MAX_REQUEST_BODY_BYTES,
            "idempotency_ttl_seconds": self.IDEMPOTENCY_TTL_SECONDS,
            "default_page_size": self.DEFAULT_PAGE_SIZE,
            "max_page_size": self.MAX_PAGE_SIZE,
            "cache_ttl_hours": self.CACHE_TTL_HOURS,
            "cache_dir": str(self.CACHE_DIR),
            "log_level": self.LOG_LEVEL,
            "ml_artifacts_dir": str(self.ML_ARTIFACTS_DIR),
            "enable_experimental_bm_classifier": self.ENABLE_EXPERIMENTAL_BM_CLASSIFIER,
            "ml_outcome_prediction_enabled": self.ML_OUTCOME_PREDICTION_ENABLED,
        }


settings = Settings()
