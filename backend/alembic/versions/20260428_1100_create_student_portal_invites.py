"""create student portal invites

Revision ID: 20260428_1100
Revises: 20260427_1700
Create Date: 2026-04-28T11:00:00Z
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "20260428_1100"
down_revision: str | None = "20260427_1700"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "student_portal_invites",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("student_id", sa.String(length=36), nullable=False),
        sa.Column("token_hash", sa.String(length=128), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("claimed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_student_portal_invites_student_id",
        "student_portal_invites",
        ["student_id"],
    )
    op.create_index(
        "ix_student_portal_invites_expires_at",
        "student_portal_invites",
        ["expires_at"],
    )
    op.create_index(
        "ix_student_portal_invites_token_hash",
        "student_portal_invites",
        ["token_hash"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("ix_student_portal_invites_token_hash", table_name="student_portal_invites")
    op.drop_index("ix_student_portal_invites_expires_at", table_name="student_portal_invites")
    op.drop_index("ix_student_portal_invites_student_id", table_name="student_portal_invites")
    op.drop_table("student_portal_invites")
