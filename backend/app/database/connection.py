"""Centralized Database Connection and Session Management for FounderForge AI 2.0.

Provides:
- Resilient SQLAlchemy engine configuration with pool_pre_ping
- SQLite foreign key constraint enforcement, WAL journal mode, and busy timeout
- Clean dependency injection generator (get_db) with guaranteed cleanup
- Context-managed transaction boundary helper (transaction)
- Database connectivity ping (ping_db) and graceful shutdown (close_db)
- Alembic migration version inspection and production deployment validation
"""
from contextlib import contextmanager
import logging
from pathlib import Path
from typing import Generator, Optional

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from app.core.config import settings

logger = logging.getLogger(__name__)

# Expected Alembic migration head revision
EXPECTED_MIGRATION_HEAD = "002_data_integrity"

# Configure connect arguments based on database backend
connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False
    connect_args["timeout"] = getattr(settings, "DB_TIMEOUT_SECONDS", 10.0)

# Create centralized SQLAlchemy engine
engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=settings.DB_POOL_PRE_PING,
    echo=settings.DB_ECHO,
)

# Enforce foreign key constraints, WAL journal mode, and busy timeout for SQLite connections
if settings.DATABASE_URL.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def set_sqlite_pragmas(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.execute("PRAGMA busy_timeout=5000;")
        # Enable WAL mode for concurrent readers and writer
        try:
            cursor.execute("PRAGMA journal_mode=WAL;")
            cursor.execute("PRAGMA synchronous=NORMAL;")
        except Exception:
            pass
        cursor.close()

# Session factory
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

# Declarative base
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency yielding an isolated database session with guaranteed closure."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def transaction(db: Session) -> Generator[Session, None, None]:
    """Context manager for multi-step database writes ensuring atomic commit or rollback."""
    try:
        yield db
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Transaction rolled back due to error: {e}")
        raise


def ping_db(timeout_seconds: float = 3.0) -> bool:
    """Verifies live database connectivity using a lightweight query."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        return False


def close_db() -> None:
    """Gracefully closes all pooled database connections on application shutdown."""
    try:
        engine.dispose()
        logger.info("Database engine connections successfully disposed.")
    except Exception as e:
        logger.warning(f"Error during database disposal: {e}")


def get_current_migration_revision() -> Optional[str]:
    """Retrieves current Alembic migration revision from the database."""
    try:
        with engine.connect() as conn:
            if settings.DATABASE_URL.startswith("sqlite"):
                table_exists = conn.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table' AND name='alembic_version'")
                ).scalar()
            else:
                table_exists = conn.execute(
                    text("SELECT to_regclass('public.alembic_version')")
                ).scalar()

            if table_exists:
                val = conn.execute(text("SELECT version_num FROM alembic_version")).scalar()
                return str(val) if val else None
    except Exception as e:
        logger.warning(f"Could not retrieve migration revision: {e}")
    return None


def run_migrations_online() -> None:
    """Executes Alembic migrations programmatically to head."""
    from alembic import command
    from alembic.config import Config

    root_dir = Path(__file__).resolve().parents[3]
    ini_path = root_dir / "alembic.ini"
    if not ini_path.exists():
        ini_path = Path(__file__).resolve().parents[2] / "alembic.ini"

    if ini_path.exists():
        alembic_cfg = Config(str(ini_path))
        alembic_cfg.set_main_option("sqlalchemy.url", settings.DATABASE_URL)
        command.upgrade(alembic_cfg, "head")
        logger.info(f"Database migrated successfully to: {get_current_migration_revision()}")
    else:
        logger.warning(f"Alembic configuration not found at {ini_path}. Falling back to Base.metadata.")
        Base.metadata.create_all(bind=engine)


def init_db() -> None:
    """Initializes database schema and verifies migration revision.

    In development and test environments, automatically applies migrations to head.
    In production, strictly validates that the database is at the expected head revision,
    preventing silent uncoordinated schema mutations.
    """
    from app.models import entities  # noqa: F401 (registers tables in Base metadata)

    current_rev = get_current_migration_revision()

    # Ensure pilot validation feedback table exists idempotently
    try:
        entities.PilotFeedback.__table__.create(bind=engine, checkfirst=True)
    except Exception as e:
        logger.warning(f"Could not initialize pilot_feedback table: {e}")

    if settings.is_production:
        if current_rev != EXPECTED_MIGRATION_HEAD:
            msg = (
                f"FATAL: Production database schema mismatch! Current revision: '{current_rev}', "
                f"Expected head: '{EXPECTED_MIGRATION_HEAD}'. Run 'alembic upgrade head' before starting application."
            )
            logger.critical(msg)
            raise RuntimeError(msg)
        logger.info(f"Production database schema verified at head revision: {current_rev}")
    else:
        if current_rev != EXPECTED_MIGRATION_HEAD:
            try:
                run_migrations_online()
            except Exception as e:
                logger.warning(f"Automatic migration check: {e}. Ensuring Base.metadata tables.")
                Base.metadata.create_all(bind=engine)
        logger.info(f"Database verified at revision: {get_current_migration_revision()}")
