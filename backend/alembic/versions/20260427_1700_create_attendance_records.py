"""create attendance records

Revision ID: 20260427_1700
Revises: 20260427_1200
Create Date: 2026-04-27 17:00:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op


revision: str = "20260427_1700"
down_revision: str | None = "20260427_1200"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "attendance_records",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("student_id", sa.String(length=36), nullable=False),
        sa.Column("class_id", sa.String(length=36), nullable=False),
        sa.Column("session_date", sa.Date(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("notes", sa.String(length=1000), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["class_id"], ["classes.id"]),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "student_id",
            "class_id",
            "session_date",
            name="uq_attendance_student_class_date",
        ),
    )
    op.create_index(
        op.f("ix_attendance_records_class_id"),
        "attendance_records",
        ["class_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_attendance_records_session_date"),
        "attendance_records",
        ["session_date"],
        unique=False,
    )
    op.create_index(
        op.f("ix_attendance_records_status"),
        "attendance_records",
        ["status"],
        unique=False,
    )
    op.create_index(
        op.f("ix_attendance_records_student_id"),
        "attendance_records",
        ["student_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_attendance_records_student_id"), table_name="attendance_records")
    op.drop_index(op.f("ix_attendance_records_status"), table_name="attendance_records")
    op.drop_index(
        op.f("ix_attendance_records_session_date"), table_name="attendance_records"
    )
    op.drop_index(op.f("ix_attendance_records_class_id"), table_name="attendance_records")
    op.drop_table("attendance_records")
