"""create engagement tables

Revision ID: 20260426_2230
Revises: 20260426_2200
Create Date: 2026-04-26 22:30:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260426_2230"
down_revision: str | None = "20260426_2200"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "class_enquiries",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("student_name", sa.String(length=300), nullable=False),
        sa.Column("guardian_name", sa.String(length=200), nullable=True),
        sa.Column("contact_email", sa.String(length=320), nullable=True),
        sa.Column("contact_phone", sa.String(length=80), nullable=True),
        sa.Column("interested_class", sa.String(length=200), nullable=True),
        sa.Column("student_age", sa.String(length=40), nullable=True),
        sa.Column("message", sa.String(length=4000), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_class_enquiries_contact_email", "class_enquiries", ["contact_email"])
    op.create_index("ix_class_enquiries_status", "class_enquiries", ["status"])

    op.create_table(
        "grade_videos",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("grade", sa.String(length=120), nullable=False),
        sa.Column("video_url", sa.String(length=1000), nullable=False),
        sa.Column("description", sa.String(length=2000), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("archived_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_grade_videos_grade", "grade_videos", ["grade"])
    op.create_index("ix_grade_videos_status", "grade_videos", ["status"])

    op.create_table(
        "consent_forms",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("student_id", sa.String(length=36), nullable=False),
        sa.Column("class_id", sa.String(length=36), nullable=True),
        sa.Column("form_type", sa.String(length=120), nullable=False),
        sa.Column("recipient_email", sa.String(length=320), nullable=True),
        sa.Column("recipient_phone", sa.String(length=80), nullable=True),
        sa.Column("delivery_methods", sa.String(length=200), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("signed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["class_id"], ["classes.id"]),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_consent_forms_class_id", "consent_forms", ["class_id"])
    op.create_index("ix_consent_forms_status", "consent_forms", ["status"])
    op.create_index("ix_consent_forms_student_id", "consent_forms", ["student_id"])

    op.create_table(
        "communication_reminders",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("student_id", sa.String(length=36), nullable=True),
        sa.Column("enquiry_id", sa.String(length=36), nullable=True),
        sa.Column("channel", sa.String(length=32), nullable=False),
        sa.Column("recipient", sa.String(length=320), nullable=False),
        sa.Column("subject", sa.String(length=200), nullable=False),
        sa.Column("message", sa.String(length=4000), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("scheduled_for", sa.DateTime(timezone=True), nullable=True),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["enquiry_id"], ["class_enquiries.id"]),
        sa.ForeignKeyConstraint(["student_id"], ["students.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_communication_reminders_enquiry_id", "communication_reminders", ["enquiry_id"])
    op.create_index("ix_communication_reminders_status", "communication_reminders", ["status"])
    op.create_index("ix_communication_reminders_student_id", "communication_reminders", ["student_id"])


def downgrade() -> None:
    op.drop_index("ix_communication_reminders_student_id", table_name="communication_reminders")
    op.drop_index("ix_communication_reminders_status", table_name="communication_reminders")
    op.drop_index("ix_communication_reminders_enquiry_id", table_name="communication_reminders")
    op.drop_table("communication_reminders")
    op.drop_index("ix_consent_forms_student_id", table_name="consent_forms")
    op.drop_index("ix_consent_forms_status", table_name="consent_forms")
    op.drop_index("ix_consent_forms_class_id", table_name="consent_forms")
    op.drop_table("consent_forms")
    op.drop_index("ix_grade_videos_status", table_name="grade_videos")
    op.drop_index("ix_grade_videos_grade", table_name="grade_videos")
    op.drop_table("grade_videos")
    op.drop_index("ix_class_enquiries_status", table_name="class_enquiries")
    op.drop_index("ix_class_enquiries_contact_email", table_name="class_enquiries")
    op.drop_table("class_enquiries")
