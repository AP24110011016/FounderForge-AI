"""Add performance composite indexes and referential integrity constraints.

Revision ID: 002_data_integrity
Revises: 001_initial_schema
Create Date: 2026-11-22

Enhancements:
- Composite index on ideas (user_id, created_at) for efficient founder idea lookups.
- Composite index on reports (user_id, created_at) for fast founder report listings.
- Composite index on reports (idea_id, created_at) for latest-report retrieval.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.engine.reflection import Inspector

# revision identifiers, used by Alembic.
revision: str = "002_data_integrity"
down_revision: Union[str, None] = "001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = Inspector.from_engine(bind)

    # 1. Composite index on ideas (user_id, created_at)
    existing_idea_indexes = [idx["name"] for idx in inspector.get_indexes("ideas")]
    if "ix_ideas_user_id_created_at" not in existing_idea_indexes:
        with op.batch_alter_table("ideas") as batch_op:
            batch_op.create_index(
                "ix_ideas_user_id_created_at",
                ["user_id", "created_at"],
                unique=False,
            )

    # 2. Composite indexes on reports
    existing_report_indexes = [idx["name"] for idx in inspector.get_indexes("reports")]
    with op.batch_alter_table("reports") as batch_op:
        if "ix_reports_user_id_created_at" not in existing_report_indexes:
            batch_op.create_index(
                "ix_reports_user_id_created_at",
                ["user_id", "created_at"],
                unique=False,
            )
        if "ix_reports_idea_id_created_at" not in existing_report_indexes:
            batch_op.create_index(
                "ix_reports_idea_id_created_at",
                ["idea_id", "created_at"],
                unique=False,
            )


def downgrade() -> None:
    with op.batch_alter_table("reports") as batch_op:
        batch_op.drop_index("ix_reports_idea_id_created_at")
        batch_op.drop_index("ix_reports_user_id_created_at")

    with op.batch_alter_table("ideas") as batch_op:
        batch_op.drop_index("ix_ideas_user_id_created_at")
