"""Centralized Database Connection and Session Management for FounderForge AI 2.0.

Provides:
- Resilient SQLAlchemy engine configuration with pool_pre_ping
- SQLite foreign key constraint enforcement on connection
- Clean dependency injection generator (get_db) with guaranteed cleanup
- Context-managed transaction boundary helper (transaction)
- Database connectivity ping (ping_db) and graceful shutdown (close_db)
"""
from contextlib import contextmanager
import logging
from typing import Generator

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from app.core.config import settings

logger = logging.getLogger(__name__)

# Configure connect arguments based on database backend
connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False

# Create centralized SQLAlchemy engine
engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=settings.DB_POOL_PRE_PING,
    echo=settings.DB_ECHO,
)

# Enforce foreign key constraints for SQLite connections
if settings.DATABASE_URL.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON;")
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


def init_db() -> None:
    """Initializes database schema from entities if tables do not exist.
    Preserves all existing data and tables with safe backward-compatible column verification.
    """
    from app.models import entities  # noqa: F401 (registers tables in Base metadata)

    Base.metadata.create_all(bind=engine)

    # Safe backward-compatible column addition for existing SQLite databases
    if settings.DATABASE_URL.startswith("sqlite"):
        try:
            with engine.connect() as conn:
                existing_cols = [
                    row[1] for row in conn.execute(text("PRAGMA table_info(users)")).fetchall()
                ]
                if existing_cols:
                    if "is_active" not in existing_cols:
                        conn.execute(text("ALTER TABLE users ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT 1"))
                        logger.info("Migrated schema: added is_active column to users table.")
                    if "is_admin" not in existing_cols:
                        conn.execute(text("ALTER TABLE users ADD COLUMN is_admin BOOLEAN NOT NULL DEFAULT 0"))
                        logger.info("Migrated schema: added is_admin column to users table.")
                    conn.commit()
        except Exception as e:
            logger.warning(f"Notice during schema column check: {e}")

    logger.info("Database tables verified and initialized.")
