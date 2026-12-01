from datetime import UTC, datetime, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from backend.app.domains.auth.errors import AuthRequiredError, InvalidCredentialsError
from backend.app.domains.auth.security import (
    PasswordHasher,
    SessionTokenGenerator,
    hash_session_token,
)
from backend.app.domains.payments.models import StudentPayment
from backend.app.domains.school_operations.models import (
    ACTIVE_STATUS,
    AttendanceRecord,
    Student,
    StudentPortalInvite,
    StudentSession,
)
from backend.app.domains.student_portal.schemas import (
    StudentPortalAttendanceRecord,
    StudentPortalPayment,
    StudentPortalProfileUpdateRequest,
)


class StudentPortalError(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class StudentChoiceRequired(StudentPortalError):
    """Several children share the email and the password; the parent must pick one."""

    def __init__(self, students: list[Student]) -> None:
        super().__init__("Choose which student to sign in as.", 409)
        self.students = [
            {"id": student.id, "name": display_name(student)} for student in students
        ]


def display_name(student: Student) -> str:
    names = [student.preferred_name or student.first_name, student.last_name]
    return " ".join(name for name in names if name) or "Student"


class StudentPortalService:
    def __init__(
        self,
        session: Session,
        session_ttl_seconds: int,
        password_hasher: PasswordHasher | None = None,
        token_generator: SessionTokenGenerator | None = None,
    ) -> None:
        self._session = session
        self._session_ttl_seconds = session_ttl_seconds
        self._password_hasher = password_hasher or PasswordHasher()
        self._token_generator = token_generator or SessionTokenGenerator()

    def login(
        self, email: str, password: str, student_id: str | None = None
    ) -> tuple[Student, str, datetime]:
        # Siblings may share a parent's email, so match on the password, not the email alone.
        candidates = self._session.scalars(
            select(Student).where(
                Student.contact_email == self._normalize_email(email),
                Student.status == ACTIVE_STATUS,
                Student.portal_enabled.is_(True),
                Student.password_hash.is_not(None),
            )
        ).all()
        matches = [
            student
            for student in candidates
            if (student_id is None or student.id == student_id)
            and self._password_hasher.verify(password, student.password_hash)
        ]
        if not matches:
            raise InvalidCredentialsError()
        if len(matches) > 1:
            raise StudentChoiceRequired(matches)
        student = matches[0]

        raw_token, expires_at = self._create_session(student)
        self._session.commit()
        return student, raw_token, expires_at

    def claim_invite(self, token: str, password: str) -> tuple[Student, str, datetime]:
        now = datetime.now(UTC)
        invite = self._session.scalar(
            select(StudentPortalInvite)
            .where(StudentPortalInvite.token_hash == hash_session_token(token))
            .options(selectinload(StudentPortalInvite.student))
        )
        if invite is None or not invite.is_valid_at(now):
            raise StudentPortalError(
                "This portal invite is invalid or has expired.",
                410,
            )

        student = invite.student
        if student.status != ACTIVE_STATUS:
            raise StudentPortalError("This student account is not active.", 403)

        student.portal_enabled = True
        student.password_hash = self._password_hasher.hash(password)
        invite.claimed_at = now
        self._session.add(invite)
        self._session.add(student)
        raw_token, expires_at = self._create_session(student)
        self._session.commit()
        return student, raw_token, expires_at

    def logout(self, raw_session_token: str | None) -> None:
        student_session = self._get_session_from_raw_token(raw_session_token)
        student_session.revoked_at = datetime.now(UTC)
        self._session.add(student_session)
        self._session.commit()

    def validate_session(self, raw_session_token: str | None) -> Student:
        student_session = self._get_session_from_raw_token(raw_session_token)
        now = datetime.now(UTC)
        if not student_session.is_valid_at(now):
            raise AuthRequiredError()

        student = self.get_student(student_session.student_id)
        if student.status != ACTIVE_STATUS or not student.portal_enabled:
            raise AuthRequiredError()

        student_session.last_seen_at = now
        self._session.add(student_session)
        self._session.commit()
        return student

    def get_student(self, student_id: str) -> Student:
        student = self._session.scalar(
            select(Student)
            .where(Student.id == student_id)
            .options(selectinload(Student.assignments))
        )
        if student is None:
            raise AuthRequiredError()
        return student

    def update_profile(
        self, student: Student, payload: StudentPortalProfileUpdateRequest
    ) -> Student:
        changes = payload.model_dump(exclude_unset=True)
        if changes.get("contact_email") is not None:
            changes["contact_email"] = self._normalize_email(changes["contact_email"])

        for key, value in changes.items():
            setattr(student, key, self._clean(value) if isinstance(value, str) else value)

        if not any([student.first_name, student.last_name, student.preferred_name]):
            raise StudentPortalError("Student requires at least one name.")

        self._session.add(student)
        self._session.commit()
        self._session.refresh(student)
        return self.get_student(student.id)

    def list_payments(self, student: Student) -> tuple[list[StudentPortalPayment], dict[str, Decimal]]:
        rows = self._session.scalars(
            select(StudentPayment)
            .where(StudentPayment.student_id == student.id)
            .options(
                selectinload(StudentPayment.payment_period),
                selectinload(StudentPayment.payment_option),
            )
            .order_by(StudentPayment.due_date.asc().nulls_last())
        ).all()

        payments: list[StudentPortalPayment] = []
        total_due = Decimal("0")
        total_paid = Decimal("0")
        total_outstanding = Decimal("0")
        for payment in rows:
            amount_due = payment.amount_due or Decimal("0")
            amount_paid = payment.amount_paid or Decimal("0")
            balance_due = max(amount_due - amount_paid, Decimal("0"))
            total_due += amount_due
            total_paid += amount_paid
            total_outstanding += balance_due
            payments.append(
                StudentPortalPayment(
                    id=payment.id,
                    payment_period_id=payment.payment_period_id,
                    payment_option_id=payment.payment_option_id,
                    amount_due=payment.amount_due,
                    amount_paid=payment.amount_paid,
                    balance_due=balance_due,
                    currency=payment.currency,
                    status=payment.status,
                    paid_on=payment.paid_on,
                    due_date=payment.due_date,
                    notes=payment.notes,
                    period_label=payment.payment_period.label
                    if payment.payment_period
                    else None,
                    period_type=payment.payment_period.period_type
                    if payment.payment_period
                    else None,
                    option_name=payment.payment_option.name
                    if payment.payment_option
                    else None,
                )
            )

        return payments, {
            "total_due": total_due,
            "total_paid": total_paid,
            "total_outstanding": total_outstanding,
        }

    def list_attendance(
        self, student: Student
    ) -> tuple[list[StudentPortalAttendanceRecord], dict[str, int]]:
        rows = self._session.scalars(
            select(AttendanceRecord)
            .where(AttendanceRecord.student_id == student.id)
            .options(selectinload(AttendanceRecord.dance_class))
            .order_by(AttendanceRecord.session_date.desc())
        ).all()

        attended_statuses = {"present", "late"}
        missed_statuses = {"absent", "excused"}
        attended_count = 0
        missed_count = 0
        records: list[StudentPortalAttendanceRecord] = []
        for row in rows:
            if row.status in attended_statuses:
                attended_count += 1
            if row.status in missed_statuses:
                missed_count += 1
            records.append(
                StudentPortalAttendanceRecord(
                    id=row.id,
                    class_id=row.class_id,
                    class_name=row.dance_class.name if row.dance_class else None,
                    session_date=row.session_date,
                    status=row.status,
                    notes=row.notes,
                    term=self._term_label(row.session_date),
                )
            )

        return records, {
            "attended_count": attended_count,
            "missed_count": missed_count,
        }

    def _create_session(self, student: Student) -> tuple[str, datetime]:
        now = datetime.now(UTC)
        issued_token = self._token_generator.issue()
        expires_at = now + timedelta(seconds=self._session_ttl_seconds)
        student.last_login_at = now
        self._session.add(
            StudentSession(
                student=student,
                session_token_hash=issued_token.token_hash,
                expires_at=expires_at,
                last_seen_at=now,
            )
        )
        return issued_token.raw, expires_at

    def _get_session_from_raw_token(
        self, raw_session_token: str | None
    ) -> StudentSession:
        if raw_session_token is None:
            raise AuthRequiredError()
        student_session = self._session.scalar(
            select(StudentSession).where(
                StudentSession.session_token_hash
                == hash_session_token(raw_session_token)
            )
        )
        if student_session is None:
            raise AuthRequiredError()
        return student_session

    @staticmethod
    def _normalize_email(email: str) -> str:
        return email.strip().lower()

    @staticmethod
    def _clean(value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None

    @staticmethod
    def _term_label(session_date) -> str:
        month_day = (session_date.month, session_date.day)
        if (10, 1) <= month_day <= (12, 22):
            return "Term 1"
        if (1, 7) <= month_day <= (3, 29):
            return "Term 2"
        if (4, 13) <= month_day <= (7, 12):
            return "Term 3"
        return "Holiday / out of term"
