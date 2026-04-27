"""create payment tables

Revision ID: 20260426_1815
Revises: 20260426_1756
Create Date: 2026-04-26T18:15:13Z
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "20260426_1815"
down_revision: str | None = "20260426_1756"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def audit_columns() -> list[sa.Column]:
    return [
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
    ]


def archive_columns() -> list[sa.Column]:
    return [
        sa.Column("status", sa.String(length=32), nullable=False),
        *audit_columns(),
        sa.Column("archived_at", sa.DateTime(timezone=True), nullable=True),
    ]


def upgrade() -> None:
    op.create_table(
        "payment_options",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("description", sa.String(length=2000), nullable=True),
        *archive_columns(),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_payment_options_name", "payment_options", ["name"], unique=False
    )
    op.create_index(
        "ix_payment_options_status", "payment_options", ["status"], unique=False
    )

    op.create_table(
        "payment_periods",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("label", sa.String(length=200), nullable=False),
        sa.Column("period_type", sa.String(length=32), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=True),
        sa.Column("end_date", sa.Date(), nullable=True),
        *archive_columns(),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_payment_periods_end_date", "payment_periods", ["end_date"], unique=False
    )
    op.create_index(
        "ix_payment_periods_period_type",
        "payment_periods",
        ["period_type"],
        unique=False,
    )
    op.create_index(
        "ix_payment_periods_start_date",
        "payment_periods",
        ["start_date"],
        unique=False,
    )
    op.create_index(
        "ix_payment_periods_status", "payment_periods", ["status"], unique=False
    )

    op.create_table(
        "student_payments",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("student_id", sa.String(length=36), nullable=False),
        sa.Column("payment_period_id", sa.String(length=36), nullable=False),
        sa.Column("payment_option_id", sa.String(length=36), nullable=True),
        sa.Column("amount_due", sa.Numeric(12, 2), nullable=True),
        sa.Column("amount_paid", sa.Numeric(12, 2), nullable=True),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("paid_on", sa.Date(), nullable=True),
        sa.Column("due_date", sa.Date(), nullable=True),
        sa.Column("notes", sa.String(length=4000), nullable=True),
        *audit_columns(),
        sa.ForeignKeyConstraint(["payment_option_id"], ["payment_options.id"]),
        sa.ForeignKeyConstraint(["payment_period_id"], ["payment_periods.id"]),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "student_id",
            "payment_period_id",
            name="uq_student_payments_student_period",
        ),
    )
    op.create_index(
        "ix_student_payments_payment_option_id",
        "student_payments",
        ["payment_option_id"],
        unique=False,
    )
    op.create_index(
        "ix_student_payments_payment_period_id",
        "student_payments",
        ["payment_period_id"],
        unique=False,
    )
    op.create_index(
        "ix_student_payments_status", "student_payments", ["status"], unique=False
    )
    op.create_index(
        "ix_student_payments_student_id",
        "student_payments",
        ["student_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_student_payments_student_id", table_name="student_payments")
    op.drop_index("ix_student_payments_status", table_name="student_payments")
    op.drop_index(
        "ix_student_payments_payment_period_id", table_name="student_payments"
    )
    op.drop_index(
        "ix_student_payments_payment_option_id", table_name="student_payments"
    )
    op.drop_table("student_payments")
    op.drop_index("ix_payment_periods_status", table_name="payment_periods")
    op.drop_index("ix_payment_periods_start_date", table_name="payment_periods")
    op.drop_index("ix_payment_periods_period_type", table_name="payment_periods")
    op.drop_index("ix_payment_periods_end_date", table_name="payment_periods")
    op.drop_table("payment_periods")
    op.drop_index("ix_payment_options_status", table_name="payment_options")
    op.drop_index("ix_payment_options_name", table_name="payment_options")
    op.drop_table("payment_options")
