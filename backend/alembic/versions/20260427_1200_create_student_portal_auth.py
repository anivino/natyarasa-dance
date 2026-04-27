"""create student portal auth

Revision ID: 20260427_1200
Revises: 20260426_2230
Create Date: 2026-04-27T12:00:00Z
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "20260427_1200"
down_revision: str | None = "20260426_2230"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("students", sa.Column("password_hash", sa.String(length=512), nullable=True))
    op.add_column(
        "students",
        sa.Column("portal_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.add_column("students", sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True))
    op.alter_column("students", "portal_enabled", server_default=None)

    op.create_table(
        "student_sessions",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("student_id", sa.String(length=36), nullable=False),
        sa.Column("session_token_hash", sa.String(length=128), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_student_sessions_student_id", "student_sessions", ["student_id"])
    op.create_index("ix_student_sessions_expires_at", "student_sessions", ["expires_at"])
    op.create_index(
        "ix_student_sessions_session_token_hash",
        "student_sessions",
        ["session_token_hash"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("ix_student_sessions_session_token_hash", table_name="student_sessions")
    op.drop_index("ix_student_sessions_expires_at", table_name="student_sessions")
    op.drop_index("ix_student_sessions_student_id", table_name="student_sessions")
    op.drop_table("student_sessions")
    op.drop_column("students", "last_login_at")
    op.drop_column("students", "portal_enabled")
    op.drop_column("students", "password_hash")
