from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy.orm import Session

from backend.app.domains.payments.errors import (
    PaymentArchivedReferenceError,
    PaymentRecordNotFoundError,
)
from backend.app.domains.payments.models import (
    ACTIVE_STATUS,
    ARCHIVED_STATUS,
    PaymentOption,
    PaymentPeriod,
    StudentPayment,
    StudentPaymentChange,
)
from backend.app.domains.payments.repository import (
    PaymentOptionRepository,
    PaymentPeriodRepository,
    StudentPaymentRepository,
)
from backend.app.domains.payments.schemas import (
    PaymentOptionCreateRequest,
    PaymentOptionUpdateRequest,
    PaymentPeriodCreateRequest,
    PaymentPeriodUpdateRequest,
    StudentPaymentUpdateRequest,
    StudentPaymentUpsertRequest,
)
from backend.app.domains.school_operations.models import Student


TRACKED_FIELDS = (
    "status",
    "amount_due",
    "amount_paid",
    "currency",
    "due_date",
    "paid_on",
    "payment_option_id",
    "notes",
)


def _as_text(value: object) -> str | None:
    if value is None:
        return None
    if isinstance(value, Decimal):
        return f"{value:.2f}"  # "45" and "45.00" are the same amount
    return str(value)


def _snapshot(payment: StudentPayment | None) -> dict[str, str | None]:
    return {
        field: None if payment is None else _as_text(getattr(payment, field))
        for field in TRACKED_FIELDS
    }


class PaymentService:
    def __init__(self, session: Session) -> None:
        self._session = session
        self._payment_options = PaymentOptionRepository(session)
        self._payment_periods = PaymentPeriodRepository(session)
        self._student_payments = StudentPaymentRepository(session)

    def list_payment_options(self, active_only: bool = True) -> list[PaymentOption]:
        return self._payment_options.list(active_only=active_only)

    def create_payment_option(
        self, payload: PaymentOptionCreateRequest
    ) -> PaymentOption:
        payment_option = PaymentOption(
            name=payload.name.strip(),
            description=payload.description,
        )
        return self._commit(self._payment_options.create(payment_option))

    def update_payment_option(
        self, payment_option_id: str, payload: PaymentOptionUpdateRequest
    ) -> PaymentOption:
        payment_option = self._require_payment_option(payment_option_id)
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(payment_option, key, value.strip() if isinstance(value, str) else value)
        return self._commit(self._payment_options.save(payment_option))

    def archive_payment_option(self, payment_option_id: str) -> PaymentOption:
        payment_option = self._require_payment_option(payment_option_id)
        self._archive(payment_option)
        return self._commit(self._payment_options.save(payment_option))

    def list_payment_periods(self, active_only: bool = True) -> list[PaymentPeriod]:
        return self._payment_periods.list(active_only=active_only)

    def create_payment_period(
        self, payload: PaymentPeriodCreateRequest
    ) -> PaymentPeriod:
        payment_period = PaymentPeriod(**payload.model_dump())
        return self._commit(self._payment_periods.create(payment_period))

    def update_payment_period(
        self, payment_period_id: str, payload: PaymentPeriodUpdateRequest
    ) -> PaymentPeriod:
        payment_period = self._require_payment_period(payment_period_id)
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(payment_period, key, value.strip() if isinstance(value, str) else value)
        return self._commit(self._payment_periods.save(payment_period))

    def archive_payment_period(self, payment_period_id: str) -> PaymentPeriod:
        payment_period = self._require_payment_period(payment_period_id)
        self._archive(payment_period)
        return self._commit(self._payment_periods.save(payment_period))

    def list_student_payments(
        self,
        student_id: str | None = None,
        payment_period_id: str | None = None,
    ) -> list[StudentPayment]:
        if student_id is not None:
            self._require_student(student_id)
        if payment_period_id is not None:
            self._require_payment_period(payment_period_id)
        return self._student_payments.list(
            student_id=student_id,
            payment_period_id=payment_period_id,
        )

    def upsert_student_payment(
        self, payload: StudentPaymentUpsertRequest, admin_user_id: str
    ) -> StudentPayment:
        self._require_active_student(payload.student_id)
        self._require_active_payment_period(payload.payment_period_id)
        if payload.payment_option_id is not None:
            self._require_active_payment_option(payload.payment_option_id)

        existing = self._student_payments.get_by_student_and_period(
            payload.student_id,
            payload.payment_period_id,
        )
        if existing is None:
            student_payment = StudentPayment(**payload.model_dump())
            self._student_payments.create(student_payment)
            self._record_change(student_payment, _snapshot(None), admin_user_id)
            return self._commit(student_payment)

        before = _snapshot(existing)
        self._apply_student_payment_changes(existing, payload.model_dump())
        self._record_change(existing, before, admin_user_id)
        return self._commit(self._student_payments.save(existing))

    def update_student_payment(
        self,
        student_payment_id: str,
        payload: StudentPaymentUpdateRequest,
        admin_user_id: str,
    ) -> StudentPayment:
        student_payment = self._require_student_payment(student_payment_id)
        changes = payload.model_dump(exclude_unset=True)
        payment_option_id = changes.get(
            "payment_option_id", student_payment.payment_option_id
        )
        if payment_option_id is not None:
            self._require_active_payment_option(payment_option_id)
        before = _snapshot(student_payment)
        self._apply_student_payment_changes(student_payment, changes)
        self._record_change(student_payment, before, admin_user_id)
        return self._commit(self._student_payments.save(student_payment))

    def get_summary(self, payment_period_id: str | None = None) -> dict[str, int]:
        if payment_period_id is not None:
            self._require_payment_period(payment_period_id)
        counts = self._student_payments.count_by_status(payment_period_id)
        paid_count = counts.get("paid", 0)
        pending_count = counts.get("pending", 0)
        overdue_count = counts.get("overdue", 0)
        return {
            "paid_count": paid_count,
            "pending_count": pending_count,
            "overdue_count": overdue_count,
            "total_count": paid_count + pending_count + overdue_count,
        }

    def _apply_student_payment_changes(
        self, student_payment: StudentPayment, changes: dict
    ) -> None:
        for key, value in changes.items():
            if isinstance(value, str):
                value = value.strip()
            setattr(student_payment, key, value)

    def _record_change(
        self,
        student_payment: StudentPayment,
        before: dict[str, str | None],
        admin_user_id: str,
    ) -> None:
        after = _snapshot(student_payment)
        changes = {
            field: [before[field], after[field]]
            for field in TRACKED_FIELDS
            if before[field] != after[field]
        }
        if changes:
            student_payment.changes.append(
                StudentPaymentChange(admin_user_id=admin_user_id, changes=changes)
            )

    def _require_payment_option(self, payment_option_id: str) -> PaymentOption:
        payment_option = self._payment_options.get_by_id(payment_option_id)
        if payment_option is None:
            raise PaymentRecordNotFoundError("Payment option")
        return payment_option

    def _require_active_payment_option(
        self, payment_option_id: str
    ) -> PaymentOption:
        payment_option = self._require_payment_option(payment_option_id)
        if payment_option.status != ACTIVE_STATUS:
            raise PaymentArchivedReferenceError(
                "Referenced payment option is archived."
            )
        return payment_option

    def _require_payment_period(self, payment_period_id: str) -> PaymentPeriod:
        payment_period = self._payment_periods.get_by_id(payment_period_id)
        if payment_period is None:
            raise PaymentRecordNotFoundError("Payment period")
        return payment_period

    def _require_active_payment_period(
        self, payment_period_id: str
    ) -> PaymentPeriod:
        payment_period = self._require_payment_period(payment_period_id)
        if payment_period.status != ACTIVE_STATUS:
            raise PaymentArchivedReferenceError(
                "Referenced payment period is archived."
            )
        return payment_period

    def _require_student_payment(self, student_payment_id: str) -> StudentPayment:
        student_payment = self._student_payments.get_by_id(student_payment_id)
        if student_payment is None:
            raise PaymentRecordNotFoundError("Student payment")
        return student_payment

    def _require_student(self, student_id: str) -> Student:
        student = self._session.get(Student, student_id)
        if student is None:
            raise PaymentRecordNotFoundError("Student")
        return student

    def _require_active_student(self, student_id: str) -> Student:
        student = self._require_student(student_id)
        if student.status != ACTIVE_STATUS:
            raise PaymentArchivedReferenceError("Referenced student is archived.")
        return student

    def _archive(self, record: object) -> None:
        setattr(record, "status", ARCHIVED_STATUS)
        setattr(record, "archived_at", datetime.now(UTC))

    def _commit(self, record):
        self._session.commit()
        return record
