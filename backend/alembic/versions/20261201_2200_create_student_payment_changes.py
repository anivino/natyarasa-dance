"""create student payment changes

Revision ID: 20261201_2200
Revises: 20260428_1100
Create Date: 2026-12-01T22:00:00Z
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "20261201_2200"
down_revision: str | None = "20260428_1100"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "student_payment_changes",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("student_payment_id", sa.String(length=36), nullable=False),
        sa.Column("admin_user_id", sa.String(length=36), nullable=True),
        sa.Column("changes", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["student_payment_id"], ["student_payments.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["admin_user_id"], ["admin_users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_student_payment_changes_student_payment_id",
        "student_payment_changes",
        ["student_payment_id"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_student_payment_changes_student_payment_id",
        table_name="student_payment_changes",
    )
    op.drop_table("student_payment_changes")
