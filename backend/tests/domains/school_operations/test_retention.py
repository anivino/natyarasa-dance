from collections.abc import Generator
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from backend.app.db.base import Base
from backend.app.domains.payments.models import PaymentPeriod, StudentPayment
from backend.app.domains.school_operations.errors import SchoolRecordNotFoundError
from backend.app.domains.school_operations.models import (
    AttendanceRecord,
    ClassEnquiry,
    CommunicationReminder,
    ConsentForm,
    DanceClass,
    RegistrationRecord,
    Student,
    StudentPortalInvite,
    StudentSession,
)
from backend.app.domains.school_operations.retention import (
    erase_enquiry,
    erase_student,
    purge_stale_enquiries,
)

NOW = datetime(2026, 12, 5, 12, 0, tzinfo=UTC)
LONG_AGO = NOW - timedelta(days=400)


@pytest.fixture()
def session() -> Generator[Session, None, None]:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as db_session:
        yield db_session


def add_enquiry(session: Session, status: str, last_contact: datetime) -> str:
    enquiry = ClassEnquiry(
        student_name="Asha", contact_email="asha@example.com", status=status,
        created_at=last_contact, updated_at=last_contact,
    )
    session.add(enquiry)
    session.flush()
    session.add(
        CommunicationReminder(
            enquiry_id=enquiry.id, channel="email", recipient="asha@example.com",
            subject="New enquiry", message="Follow up", status="pending_provider",
        )
    )
    session.commit()
    return enquiry.id


def count(session: Session, model, **filters) -> int:
    return session.scalar(select(func.count()).select_from(model).filter_by(**filters))


def test_purge_deletes_stale_enquiries_that_did_not_lead_to_joining(session: Session) -> None:
    stale = add_enquiry(session, "contacted", LONG_AGO)
    joined = add_enquiry(session, "joined", LONG_AGO)
    recent = add_enquiry(session, "new", NOW - timedelta(days=30))

    assert purge_stale_enquiries(session, NOW) == 1

    assert set(session.scalars(select(ClassEnquiry.id))) == {joined, recent}
    assert count(session, CommunicationReminder, enquiry_id=stale) == 0
    assert count(session, CommunicationReminder, enquiry_id=joined) == 1


def test_erase_enquiry_removes_it_and_its_notes(session: Session) -> None:
    enquiry_id = add_enquiry(session, "new", NOW)

    erase_enquiry(session, enquiry_id)

    assert count(session, ClassEnquiry) == 0
    assert count(session, CommunicationReminder) == 0


def test_erase_student_clears_personal_details_but_keeps_payments(session: Session) -> None:
    student = Student(
        first_name="Leela", last_name="Nair", preferred_name="Lee",
        contact_email="leela@example.com", contact_phone="07700900123",
        guardian_name="Priya Nair", notes="Allergic to nuts", password_hash="hash",
        portal_enabled=True, status="active",
    )
    period = PaymentPeriod(label="Autumn 2026", period_type="term")
    dance_class = DanceClass(name="Bharatanatyam Juniors", schedule_label="Saturdays 10:00")
    session.add_all([student, period, dance_class])
    session.flush()
    session.add_all([
        StudentSession(student_id=student.id, session_token_hash="t1", expires_at=NOW),
        StudentPortalInvite(student_id=student.id, token_hash="i1", expires_at=NOW),
        CommunicationReminder(
            student_id=student.id, channel="email", recipient="leela@example.com",
            subject="Hi", message="Hi", status="sent",
        ),
        ConsentForm(student_id=student.id, recipient_email="leela@example.com", delivery_methods="email"),
        RegistrationRecord(student_id=student.id, student_name="Leela Nair", contact_email="leela@example.com"),
        StudentPayment(
            student_id=student.id, payment_period_id=period.id, amount_due=Decimal("45.00"),
            status="paid", paid_on=date(2026, 10, 1),
        ),
        AttendanceRecord(
            student_id=student.id, class_id=dance_class.id, session_date=date(2026, 10, 3),
            status="excused", notes="Felt unwell",
        ),
    ])
    session.commit()

    erase_student(session, student.id)

    erased = session.get(Student, student.id)
    assert (erased.first_name, erased.status, erased.portal_enabled) == ("Erased", "archived", False)
    assert [
        erased.last_name, erased.preferred_name, erased.contact_email, erased.contact_phone,
        erased.guardian_name, erased.notes, erased.password_hash,
    ] == [None] * 7
    for model in (StudentSession, StudentPortalInvite, CommunicationReminder, ConsentForm, RegistrationRecord):
        assert count(session, model, student_id=student.id) == 0, model.__name__
    assert count(session, StudentPayment, student_id=student.id) == 1
    # Attendance stays for the class register, but free-text notes about the child go.
    attendance = session.scalars(select(AttendanceRecord).filter_by(student_id=student.id)).all()
    assert [(row.status, row.notes) for row in attendance] == [("excused", None)]


def test_erase_unknown_student_says_so(session: Session) -> None:
    with pytest.raises(SchoolRecordNotFoundError):
        erase_student(session, "no-such-student")
