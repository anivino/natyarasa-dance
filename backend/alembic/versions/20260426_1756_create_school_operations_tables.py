"""create school operations tables

Revision ID: 20260426_1756
Revises: 20260426_1554
Create Date: 2026-04-26T17:56:12Z
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "20260426_1756"
down_revision: str | None = "20260426_1554"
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
        "programs",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.String(length=2000), nullable=True),
        sa.Column("level", sa.String(length=120), nullable=True),
        sa.Column("age_group", sa.String(length=120), nullable=True),
        *archive_columns(),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_programs_status", "programs", ["status"], unique=False)
    op.create_index("ix_programs_title", "programs", ["title"], unique=False)

    op.create_table(
        "dance_options",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("normalized_name", sa.String(length=200), nullable=False),
        sa.Column("description", sa.String(length=2000), nullable=True),
        *archive_columns(),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_dance_options_normalized_name",
        "dance_options",
        ["normalized_name"],
        unique=True,
    )
    op.create_index(
        "ix_dance_options_status", "dance_options", ["status"], unique=False
    )

    op.create_table(
        "program_dance_options",
        sa.Column("program_id", sa.String(length=36), nullable=False),
        sa.Column("dance_option_id", sa.String(length=36), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=True,
        ),
        sa.ForeignKeyConstraint(["dance_option_id"], ["dance_options.id"]),
        sa.ForeignKeyConstraint(["program_id"], ["programs.id"]),
        sa.PrimaryKeyConstraint("program_id", "dance_option_id"),
    )

    op.create_table(
        "classes",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("schedule_label", sa.String(length=300), nullable=False),
        sa.Column("day_of_week", sa.String(length=32), nullable=True),
        sa.Column("start_time", sa.String(length=16), nullable=True),
        sa.Column("end_time", sa.String(length=16), nullable=True),
        sa.Column("timezone", sa.String(length=80), nullable=True),
        sa.Column("capacity", sa.Integer(), nullable=True),
        sa.Column("program_id", sa.String(length=36), nullable=True),
        sa.Column("dance_option_id", sa.String(length=36), nullable=True),
        *archive_columns(),
        sa.ForeignKeyConstraint(["dance_option_id"], ["dance_options.id"]),
        sa.ForeignKeyConstraint(["program_id"], ["programs.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_classes_dance_option_id", "classes", ["dance_option_id"], unique=False
    )
    op.create_index("ix_classes_program_id", "classes", ["program_id"], unique=False)
    op.create_index("ix_classes_status", "classes", ["status"], unique=False)

    op.create_table(
        "students",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("first_name", sa.String(length=120), nullable=True),
        sa.Column("last_name", sa.String(length=120), nullable=True),
        sa.Column("preferred_name", sa.String(length=120), nullable=True),
        sa.Column("contact_email", sa.String(length=320), nullable=True),
        sa.Column("contact_phone", sa.String(length=80), nullable=True),
        sa.Column("guardian_name", sa.String(length=200), nullable=True),
        sa.Column("notes", sa.String(length=4000), nullable=True),
        *archive_columns(),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_students_contact_email", "students", ["contact_email"], unique=False
    )
    op.create_index("ix_students_last_name", "students", ["last_name"], unique=False)
    op.create_index("ix_students_status", "students", ["status"], unique=False)

    op.create_table(
        "student_assignments",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("student_id", sa.String(length=36), nullable=False),
        sa.Column("class_id", sa.String(length=36), nullable=True),
        sa.Column("program_id", sa.String(length=36), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        *audit_columns(),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["class_id"], ["classes.id"]),
        sa.ForeignKeyConstraint(["program_id"], ["programs.id"]),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_student_assignments_class_id",
        "student_assignments",
        ["class_id"],
        unique=False,
    )
    op.create_index(
        "ix_student_assignments_program_id",
        "student_assignments",
        ["program_id"],
        unique=False,
    )
    op.create_index(
        "ix_student_assignments_status",
        "student_assignments",
        ["status"],
        unique=False,
    )
    op.create_index(
        "ix_student_assignments_student_id",
        "student_assignments",
        ["student_id"],
        unique=False,
    )

    op.create_table(
        "registration_records",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("student_id", sa.String(length=36), nullable=False),
        sa.Column("source", sa.String(length=120), nullable=False),
        sa.Column("student_name", sa.String(length=300), nullable=False),
        sa.Column("contact_email", sa.String(length=320), nullable=True),
        sa.Column("contact_phone", sa.String(length=80), nullable=True),
        sa.Column("guardian_name", sa.String(length=200), nullable=True),
        sa.Column("requested_program_id", sa.String(length=36), nullable=True),
        sa.Column("requested_class_id", sa.String(length=36), nullable=True),
        sa.Column("notes", sa.String(length=4000), nullable=True),
        *audit_columns(),
        sa.ForeignKeyConstraint(["requested_class_id"], ["classes.id"]),
        sa.ForeignKeyConstraint(["requested_program_id"], ["programs.id"]),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_registration_records_contact_email",
        "registration_records",
        ["contact_email"],
        unique=False,
    )
    op.create_index(
        "ix_registration_records_student_id",
        "registration_records",
        ["student_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_registration_records_student_id", table_name="registration_records")
    op.drop_index(
        "ix_registration_records_contact_email", table_name="registration_records"
    )
    op.drop_table("registration_records")
    op.drop_index(
        "ix_student_assignments_student_id", table_name="student_assignments"
    )
    op.drop_index("ix_student_assignments_status", table_name="student_assignments")
    op.drop_index("ix_student_assignments_program_id", table_name="student_assignments")
    op.drop_index("ix_student_assignments_class_id", table_name="student_assignments")
    op.drop_table("student_assignments")
    op.drop_index("ix_students_status", table_name="students")
    op.drop_index("ix_students_last_name", table_name="students")
    op.drop_index("ix_students_contact_email", table_name="students")
    op.drop_table("students")
    op.drop_index("ix_classes_status", table_name="classes")
    op.drop_index("ix_classes_program_id", table_name="classes")
    op.drop_index("ix_classes_dance_option_id", table_name="classes")
    op.drop_table("classes")
    op.drop_table("program_dance_options")
    op.drop_index("ix_dance_options_status", table_name="dance_options")
    op.drop_index("ix_dance_options_normalized_name", table_name="dance_options")
    op.drop_table("dance_options")
    op.drop_index("ix_programs_title", table_name="programs")
    op.drop_index("ix_programs_status", table_name="programs")
    op.drop_table("programs")
