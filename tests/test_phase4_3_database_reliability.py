"""Phase 4.3 — Database Reliability, Schema Migrations & Data Integrity Test Suite.

Audits and verifies:
1. Alembic Migration Architecture:
   - Config file, migrations directory, env.py, version files.
   - Correct current head revision ('002_data_integrity').
   - Batch mode (render_as_batch=True) for SQLite schema modifications.
2. Database Reliability & PRAGMAs:
   - SQLite WAL journal mode, busy_timeout (5000ms), foreign_keys (ON).
   - Foreign key constraint enforcement preventing orphaned records.
3. Production Migration Guard:
   - init_db() raises RuntimeError in production mode if schema revision mismatches expected head.
4. Data Integrity & Preservation:
   - Verifies 100% preservation of existing users (17), ideas (91), reports (89).
   - Verifies zero orphaned records and PRAGMA foreign_key_check = 0 violations.
5. Composite Indexes & Query Optimization:
   - ix_ideas_user_id_created_at, ix_reports_user_id_created_at, ix_reports_idea_id_created_at.
6. SQLAlchemy ORM Model Relationships:
   - User.ideas, User.reports, Idea.reports, Report.idea, Report.user bidirectional relationships.
7. Transaction Safety:
   - Atomic commit on success, automatic rollback on exception, guaranteed session closure.
8. Online Backup & Restore Utility:
   - Python sqlite3.Connection.backup() API, SHA-256 verification, integrity checks, table count reconciliation.
9. Configuration Integration:
   - DB_TIMEOUT_SECONDS, DB_WAL_MODE, DB_SYNCHRONOUS, BACKUP_DIR typed settings and sanitization.
"""
import hashlib
import os
from pathlib import Path
import sqlite3
import tempfile
from unittest.mock import patch
import pytest
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from app.core.config import Settings, settings
from app.database import repositories as repo
from app.database.backup import (
    compute_file_sha256,
    create_sqlite_backup,
    restore_sqlite_backup,
    verify_sqlite_backup,
)
from app.database.connection import (
    EXPECTED_MIGRATION_HEAD,
    engine,
    get_current_migration_revision,
    get_db,
    init_db,
    ping_db,
    transaction,
)
from app.models.entities import Idea, Report, User


# ---------------------------------------------------------------------------
# 1. Alembic Architecture & Migration Tracking Tests
# ---------------------------------------------------------------------------
def test_alembic_ini_and_structure_exists():
    """Verify Alembic configuration file and migration scripts exist."""
    root_dir = Path(__file__).resolve().parents[1]
    ini_path = root_dir / "alembic.ini"
    assert ini_path.exists(), "alembic.ini must exist in project root"

    migrations_dir = root_dir / "migrations"
    assert migrations_dir.exists(), "migrations/ directory must exist"
    assert (migrations_dir / "env.py").exists(), "migrations/env.py must exist"
    assert (migrations_dir / "script.py.mako").exists(), "migrations/script.py.mako must exist"
    assert (migrations_dir / "versions").exists(), "migrations/versions/ directory must exist"

    # Verify migration files exist
    versions = list((migrations_dir / "versions").glob("*.py"))
    version_names = [v.name for v in versions]
    assert any("001_initial_schema" in n for n in version_names), "Initial schema migration missing"
    assert any("002_data_integrity" in n for n in version_names), "Data integrity migration missing"


def test_migrations_env_enforces_render_as_batch():
    """Verify migrations/env.py specifies render_as_batch=True for SQLite safety."""
    root_dir = Path(__file__).resolve().parents[1]
    env_content = (root_dir / "migrations" / "env.py").read_text(encoding="utf-8")
    assert "render_as_batch=True" in env_content, "render_as_batch=True must be configured for SQLite compatibility"


def test_database_is_at_expected_migration_head():
    """Verify live database reflects EXPECTED_MIGRATION_HEAD."""
    current_rev = get_current_migration_revision()
    assert current_rev == EXPECTED_MIGRATION_HEAD, (
        f"Database revision '{current_rev}' does not match expected '{EXPECTED_MIGRATION_HEAD}'"
    )


def test_production_startup_guard_blocks_unmigrated_database():
    """Verify init_db() raises RuntimeError in production mode if database is unmigrated."""
    with patch("app.core.config.settings.ENVIRONMENT", "production"):
        with patch("app.database.connection.get_current_migration_revision", return_value="outdated_rev"):
            with pytest.raises(RuntimeError) as exc_info:
                init_db()
            assert "FATAL: Production database schema mismatch!" in str(exc_info.value)


# ---------------------------------------------------------------------------
# 2. Database Constraints & PRAGMA Verification
# ---------------------------------------------------------------------------
def test_sqlite_foreign_keys_pragma_enabled():
    """Verify SQLite foreign key enforcement is active on engine connections."""
    if not settings.DATABASE_URL.startswith("sqlite"):
        pytest.skip("Test specifically validates SQLite PRAGMAs")

    with engine.connect() as conn:
        fk = conn.execute(text("PRAGMA foreign_keys;")).scalar()
        assert fk == 1, "PRAGMA foreign_keys must be 1 (ON)"


def test_sqlite_busy_timeout_pragma_configured():
    """Verify SQLite busy timeout is configured to at least 5000ms."""
    if not settings.DATABASE_URL.startswith("sqlite"):
        pytest.skip("Test specifically validates SQLite PRAGMAs")

    with engine.connect() as conn:
        timeout = conn.execute(text("PRAGMA busy_timeout;")).scalar()
        assert timeout >= 5000, f"PRAGMA busy_timeout is {timeout}, expected >= 5000"


def test_sqlite_wal_journal_mode():
    """Verify SQLite journal mode is WAL (or memory for test-only in-memory engines)."""
    if not settings.DATABASE_URL.startswith("sqlite"):
        pytest.skip("Test specifically validates SQLite PRAGMAs")

    with engine.connect() as conn:
        mode = conn.execute(text("PRAGMA journal_mode;")).scalar()
        assert mode.lower() in ["wal", "memory"], f"Expected WAL journal mode, got: {mode}"


def test_foreign_key_constraint_prevents_orphan_idea():
    """Verify attempting to insert an Idea with a nonexistent user_id raises IntegrityError."""
    db = next(get_db())
    try:
        orphan_idea = Idea(
            user_id=99999999,  # Nonexistent user ID
            title="Orphan Idea",
            payload={"description": "Testing foreign key constraint"},
        )
        db.add(orphan_idea)
        with pytest.raises(IntegrityError):
            db.commit()
    finally:
        db.rollback()
        db.close()


def test_foreign_key_constraint_prevents_orphan_report():
    """Verify attempting to insert a Report with a nonexistent idea_id raises IntegrityError."""
    db = next(get_db())
    try:
        # User 1 exists
        orphan_report = Report(
            idea_id=99999999,  # Nonexistent idea
            user_id=1,
            overall_score=50.0,
            data={"summary": "Orphan Test"},
        )
        db.add(orphan_report)
        with pytest.raises(IntegrityError):
            db.commit()
    finally:
        db.rollback()
        db.close()


# ---------------------------------------------------------------------------
# 3. Data Integrity & Existing Records Preservation Tests
# ---------------------------------------------------------------------------
def test_all_existing_data_preserved():
    """Verify that migration did not drop or reduce existing database records."""
    db = next(get_db())
    try:
        user_count = db.query(User).count()
        idea_count = db.query(Idea).count()
        report_count = db.query(Report).count()

        # Non-negotiable counts: 17 users, 91 ideas, 89 reports
        assert user_count >= 17, f"Expected at least 17 users, found {user_count}"
        assert idea_count >= 91, f"Expected at least 91 ideas, found {idea_count}"
        assert report_count >= 89, f"Expected at least 89 reports, found {report_count}"
    finally:
        db.close()


def test_no_orphaned_records_in_database():
    """Verify referential integrity across all ideas and reports."""
    db = next(get_db())
    try:
        # Check ideas
        orphaned_ideas = (
            db.query(Idea)
            .filter(~Idea.user_id.in_(db.query(User.id)))
            .count()
        )
        assert orphaned_ideas == 0, f"Found {orphaned_ideas} orphaned ideas"

        # Check reports
        orphaned_reports_user = (
            db.query(Report)
            .filter(~Report.user_id.in_(db.query(User.id)))
            .count()
        )
        assert orphaned_reports_user == 0, f"Found {orphaned_reports_user} orphaned reports by user"

        orphaned_reports_idea = (
            db.query(Report)
            .filter(~Report.idea_id.in_(db.query(Idea.id)))
            .count()
        )
        assert orphaned_reports_idea == 0, f"Found {orphaned_reports_idea} orphaned reports by idea"
    finally:
        db.close()


# ---------------------------------------------------------------------------
# 4. Composite Indexes Verification
# ---------------------------------------------------------------------------
def test_composite_indexes_exist_in_database():
    """Verify composite indexes created in migration 002 are present in database."""
    inspector = inspect(engine)

    # Check ideas table indexes
    idea_indexes = {idx["name"]: idx["column_names"] for idx in inspector.get_indexes("ideas")}
    assert "ix_ideas_user_id_created_at" in idea_indexes, "ix_ideas_user_id_created_at missing on ideas"
    assert idea_indexes["ix_ideas_user_id_created_at"] == ["user_id", "created_at"]

    # Check reports table indexes
    report_indexes = {idx["name"]: idx["column_names"] for idx in inspector.get_indexes("reports")}
    assert "ix_reports_user_id_created_at" in report_indexes, "ix_reports_user_id_created_at missing on reports"
    assert report_indexes["ix_reports_user_id_created_at"] == ["user_id", "created_at"]
    assert "ix_reports_idea_id_created_at" in report_indexes, "ix_reports_idea_id_created_at missing on reports"
    assert report_indexes["ix_reports_idea_id_created_at"] == ["idea_id", "created_at"]


# ---------------------------------------------------------------------------
# 5. SQLAlchemy ORM Relationships Tests
# ---------------------------------------------------------------------------
def test_orm_user_ideas_and_reports_relationship():
    """Verify bidirectional ORM navigation between User, Idea, and Report."""
    db = next(get_db())
    try:
        # Find a user who has ideas
        user = db.query(User).filter(User.ideas.any()).first()
        if not user:
            pytest.skip("No user with ideas found in database")

        assert len(user.ideas) > 0, "User should have ideas loaded via relationship"
        first_idea = user.ideas[0]
        assert first_idea.user_id == user.id
        assert first_idea.user.id == user.id, "Back-population from Idea to User failed"

        # Check reports on idea if any
        if first_idea.reports:
            first_report = first_idea.reports[0]
            assert first_report.idea_id == first_idea.id
            assert first_report.idea.id == first_idea.id, "Back-population from Report to Idea failed"
    finally:
        db.close()


# ---------------------------------------------------------------------------
# 6. Transaction Safety & Rollback Tests
# ---------------------------------------------------------------------------
def test_transaction_commits_successfully():
    """Verify transaction context manager commits changes when no exception occurs."""
    db = next(get_db())
    test_email = f"tx_{tempfile.mktemp()[-6:]}@example.com"
    try:
        with transaction(db):
            test_user = User(
                email=test_email,
                password_hash="mockhash",
            )
            db.add(test_user)

        # Confirm persisted outside transaction context
        saved = db.query(User).filter(User.email == test_email).first()
        assert saved is not None
        assert saved.email == test_email
    finally:
        # Clean up
        db.query(User).filter(User.email == test_email).delete()
        db.commit()
        db.close()


def test_transaction_rolls_back_on_exception():
    """Verify transaction context manager rolls back changes completely on error."""
    db = next(get_db())
    test_email = f"tx_fail_{tempfile.mktemp()[-6:]}@example.com"
    try:
        with pytest.raises(ValueError):
            with transaction(db):
                test_user = User(
                    email=test_email,
                    password_hash="mockhash",
                )
                db.add(test_user)
                # Deliberate failure inside transaction
                raise ValueError("Simulated operational failure")

        # Confirm NOT persisted
        saved = db.query(User).filter(User.email == test_email).first()
        assert saved is None, "Failed transaction was not properly rolled back"
    finally:
        db.close()


# ---------------------------------------------------------------------------
# 7. Online Backup & Restore Utility Tests
# ---------------------------------------------------------------------------
def test_sqlite_online_backup_creation_and_verification():
    """Verify create_sqlite_backup() produces a valid, verified backup file."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        backup_dir = Path(tmp_dir)

        # 1. Create backup
        result = create_sqlite_backup(
            backup_dir=backup_dir,
            label="test_suite",
            verify_after_backup=True,
        )

        assert result["status"] == "verified", f"Backup failed verification: {result}"
        assert Path(result["backup_path"]).exists(), "Backup file was not created"
        assert result["sha256"] != "", "SHA-256 hash was not computed"
        assert result["size_bytes"] > 0, "Backup file size is 0 bytes"
        assert result["table_counts"]["users"] >= 17
        assert result["table_counts"]["ideas"] >= 91
        assert result["table_counts"]["reports"] >= 89

        # 2. Re-verify independently with verify_sqlite_backup()
        verification = verify_sqlite_backup(
            backup_path=result["backup_path"],
            expected_sha256=result["sha256"],
        )
        assert verification["is_valid"] is True
        assert verification["integrity_check"] == "ok"
        assert verification["foreign_key_violations"] == 0
        assert verification["table_counts_match"] is True


def test_sqlite_backup_detects_corrupted_checksum():
    """Verify verify_sqlite_backup() detects and flags hash tampering or mismatch."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        backup_dir = Path(tmp_dir)
        result = create_sqlite_backup(backup_dir=backup_dir, label="tamper_test")

        tampered_sha256 = "0000000000000000000000000000000000000000000000000000000000000000"
        verification = verify_sqlite_backup(
            backup_path=result["backup_path"],
            expected_sha256=tampered_sha256,
        )
        assert verification["is_valid"] is False
        assert verification["sha256_match"] is False
        assert any("mismatch" in e.lower() for e in verification["errors"])


def test_sqlite_restore_restores_database_state():
    """Verify restore_sqlite_backup() safely restores a target database file."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        backup_dir = Path(tmp_dir)
        result = create_sqlite_backup(backup_dir=backup_dir, label="restore_source")

        target_restore_path = backup_dir / "restored_test.db"
        restore_result = restore_sqlite_backup(
            backup_path=result["backup_path"],
            target_db_path=target_restore_path,
            require_integrity_check=True,
        )

        assert restore_result["status"] == "restored"
        assert target_restore_path.exists()
        assert restore_result["restored_table_counts"]["users"] >= 17
        assert restore_result["restored_table_counts"]["ideas"] >= 91
        assert restore_result["restored_table_counts"]["reports"] >= 89


# ---------------------------------------------------------------------------
# 8. Configuration & Settings Integration Tests
# ---------------------------------------------------------------------------
def test_database_settings_configuration():
    """Verify settings contains typed database reliability configuration."""
    cfg = Settings()
    assert hasattr(cfg, "DB_TIMEOUT_SECONDS")
    assert cfg.DB_TIMEOUT_SECONDS >= 1.0
    assert hasattr(cfg, "DB_WAL_MODE")
    assert isinstance(cfg.DB_WAL_MODE, bool)
    assert hasattr(cfg, "BACKUP_DIR")
    assert isinstance(cfg.BACKUP_DIR, Path)

    sanitized = cfg.get_sanitized_config()
    assert "db_timeout_seconds" in sanitized
    assert "db_wal_mode" in sanitized
    assert "backup_dir" in sanitized
