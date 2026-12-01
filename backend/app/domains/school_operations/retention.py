"""Keeps the privacy page's promises about how long personal data is kept.

- Enquiries that did not lead to joining are deleted 12 months after the last
  contact (the worker runs this daily).
- A deletion request is handled from the command line:
    python -m backend.app.domains.school_operations.retention erase-student <id>
    python -m backend.app.domains.school_operations.retention erase-enquiry <id>
  Erasing a student keeps payment records (kept for tax) and attendance marks,
  but removes everything that identifies the student, including attendance notes.
"""

import argparse
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from backend.app.domains.school_operations.errors import SchoolRecordNotFoundError
from backend.app.domains.school_operations.models import (
    AttendanceRecord,
    ClassEnquiry,
    CommunicationReminder,
    ConsentForm,
    RegistrationRecord,
    Student,
    StudentPortalInvite,
    StudentSession,
)
from backend.app.domains.school_operations.repository import archive_record

# Keep in step with enquiryRetentionMonths in frontend/lib/site-content.ts.
ENQUIRY_RETENTION_DAYS = 365


def purge_stale_enquiries(session: Session, now: datetime) -> int:
    cutoff = now - timedelta(days=ENQUIRY_RETENTION_DAYS)
    stale_ids = list(
        session.scalars(
            select(ClassEnquiry.id).where(
                ClassEnquiry.status != "joined", ClassEnquiry.updated_at < cutoff
            )
        )
    )
    if stale_ids:
        session.execute(
            delete(CommunicationReminder).where(CommunicationReminder.enquiry_id.in_(stale_ids))
        )
        session.execute(delete(ClassEnquiry).where(ClassEnquiry.id.in_(stale_ids)))
    session.commit()
    return len(stale_ids)


def erase_enquiry(session: Session, enquiry_id: str) -> None:
    if session.get(ClassEnquiry, enquiry_id) is None:
        raise SchoolRecordNotFoundError("Enquiry")
    session.execute(delete(CommunicationReminder).where(CommunicationReminder.enquiry_id == enquiry_id))
    session.execute(delete(ClassEnquiry).where(ClassEnquiry.id == enquiry_id))
    session.commit()


def erase_student(session: Session, student_id: str) -> None:
    student = session.get(Student, student_id)
    if student is None:
        raise SchoolRecordNotFoundError("Student")
    for model in (StudentSession, StudentPortalInvite, CommunicationReminder, ConsentForm, RegistrationRecord):
        session.execute(delete(model).where(model.student_id == student_id))
    session.execute(
        update(AttendanceRecord).where(AttendanceRecord.student_id == student_id).values(notes=None)
    )
    student.first_name = "Erased"
    for field in (
        "last_name", "preferred_name", "contact_email", "contact_phone",
        "guardian_name", "notes", "password_hash", "last_login_at",
    ):
        setattr(student, field, None)
    student.portal_enabled = False
    archive_record(student, datetime.now(UTC))
    session.commit()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["erase-student", "erase-enquiry"])
    parser.add_argument("record_id")
    args = parser.parse_args()

    from backend.app.db.session import SessionLocal

    with SessionLocal() as session:
        try:
            if args.action == "erase-student":
                erase_student(session, args.record_id)
            else:
                erase_enquiry(session, args.record_id)
        except SchoolRecordNotFoundError as error:
            raise SystemExit(error.message) from error
    print(f"Done: {args.action} {args.record_id}")


if __name__ == "__main__":
    main()
