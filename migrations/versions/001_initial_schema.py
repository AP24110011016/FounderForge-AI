"""Initial baseline schema for FounderForge AI 2.0.

Revision ID: 001_initial_schema
Revises: None
Create Date: 2026-11-22

Baseline tables:
- users
- ideas
- reports
- dataset_registry
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.engine.reflection import Inspector

# revision identifiers, used by Alembic.
revision: str = "001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Safe baseline strategy: inspect existing database
    bind = op.get_bind()
    inspector = Inspector.from_engine(bind)
    existing_tables = inspector.get_table_names()

    # 1. users table
    if "users" not in existing_tables:
        op.create_table(
            "users",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("email", sa.String(length=255), nullable=False),
            sa.Column("password_hash", sa.String(length=255), nullable=False),
            sa.Column("is_active", sa.Boolean(), server_default="1", nullable=False),
            sa.Column("is_admin", sa.Boolean(), server_default="0", nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)

    # 2. ideas table
    if "ideas" not in existing_tables:
        op.create_table(
            "ideas",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("user_id", sa.Integer(), nullable=False),
            sa.Column("title", sa.String(length=200), nullable=False),
            sa.Column("payload", sa.JSON(), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_ideas_user_id"),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index(op.f("ix_ideas_user_id"), "ideas", ["user_id"], unique=False)

    # 3. reports table
    if "reports" not in existing_tables:
        op.create_table(
            "reports",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("idea_id", sa.Integer(), nullable=False),
            sa.Column("user_id", sa.Integer(), nullable=False),
            sa.Column("overall_score", sa.Float(), nullable=False),
            sa.Column("data", sa.JSON(), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
            sa.ForeignKeyConstraint(["idea_id"], ["ideas.id"], name="fk_reports_idea_id"),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_reports_user_id"),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index(op.f("ix_reports_idea_id"), "reports", ["idea_id"], unique=False)
        op.create_index(op.f("ix_reports_user_id"), "reports", ["user_id"], unique=False)

    # 4. dataset_registry table
    if "dataset_registry" not in existing_tables:
        op.create_table(
            "dataset_registry",
            sa.Column("id", sa.String(length=50), nullable=False),
            sa.Column("name", sa.String(length=200), nullable=False),
            sa.Column("source_organization", sa.String(length=200), nullable=False),
            sa.Column("source_url", sa.String(length=500), nullable=False),
            sa.Column("access_method", sa.String(length=50), nullable=False),
            sa.Column("dataset_description", sa.String(length=1000), nullable=False),
            sa.Column("dataset_type", sa.String(length=100), nullable=False),
            sa.Column("license", sa.String(length=100), nullable=False),
            sa.Column("license_restrictions", sa.String(length=500), nullable=False),
            sa.Column("commercial_usage", sa.String(length=100), nullable=False),
            sa.Column("geographic_coverage", sa.String(length=200), nullable=False),
            sa.Column("industry_coverage", sa.String(length=200), nullable=False),
            sa.Column("dataset_version", sa.String(length=50), nullable=False),
            sa.Column("total_records", sa.Integer(), nullable=True),
            sa.Column("records_processed", sa.Integer(), nullable=True),
            sa.Column("records_rejected", sa.Integer(), nullable=True),
            sa.Column("data_quality_score", sa.Float(), nullable=True),
            sa.Column("sync_status", sa.String(length=50), nullable=True),
            sa.Column("last_successful_sync", sa.DateTime(timezone=True), nullable=True),
            sa.Column("schema_definition", sa.JSON(), nullable=True),
            sa.Column("provenance_metadata", sa.JSON(), nullable=True),
            sa.PrimaryKeyConstraint("id"),
        )


def downgrade() -> None:
    # Downgrade drops tables in reverse dependency order
    op.drop_table("dataset_registry")
    op.drop_table("reports")
    op.drop_table("ideas")
    op.drop_table("users")
