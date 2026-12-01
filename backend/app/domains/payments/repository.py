from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from backend.app.domains.payments.models import (
    ACTIVE_STATUS,
    PaymentOption,
    PaymentPeriod,
    StudentPayment,
    StudentPaymentChange,
)


class PaymentOptionRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, payment_option: PaymentOption) -> PaymentOption:
        self._session.add(payment_option)
        self._session.flush()
        return payment_option

    def get_by_id(self, payment_option_id: str) -> PaymentOption | None:
        return self._session.get(PaymentOption, payment_option_id)

    def list(self, active_only: bool = True) -> list[PaymentOption]:
        statement = select(PaymentOption)
        if active_only:
            statement = statement.where(PaymentOption.status == ACTIVE_STATUS)
        return list(self._session.scalars(statement.order_by(PaymentOption.name)))

    def save(self, payment_option: PaymentOption) -> PaymentOption:
        self._session.add(payment_option)
        self._session.flush()
        return payment_option


class PaymentPeriodRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, payment_period: PaymentPeriod) -> PaymentPeriod:
        self._session.add(payment_period)
        self._session.flush()
        return payment_period

    def get_by_id(self, payment_period_id: str) -> PaymentPeriod | None:
        return self._session.get(PaymentPeriod, payment_period_id)

    def list(self, active_only: bool = True) -> list[PaymentPeriod]:
        statement = select(PaymentPeriod)
        if active_only:
            statement = statement.where(PaymentPeriod.status == ACTIVE_STATUS)
        return list(self._session.scalars(statement.order_by(PaymentPeriod.label)))

    def save(self, payment_period: PaymentPeriod) -> PaymentPeriod:
        self._session.add(payment_period)
        self._session.flush()
        return payment_period


class StudentPaymentRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, student_payment: StudentPayment) -> StudentPayment:
        self._session.add(student_payment)
        self._session.flush()
        return student_payment

    def get_by_id(self, student_payment_id: str) -> StudentPayment | None:
        return self._session.get(StudentPayment, student_payment_id)

    def get_by_student_and_period(
        self, student_id: str, payment_period_id: str
    ) -> StudentPayment | None:
        statement = select(StudentPayment).where(
            StudentPayment.student_id == student_id,
            StudentPayment.payment_period_id == payment_period_id,
        )
        return self._session.scalar(statement)

    def list(
        self,
        student_id: str | None = None,
        payment_period_id: str | None = None,
    ) -> list[StudentPayment]:
        statement = select(StudentPayment).options(
            selectinload(StudentPayment.payment_period),
            selectinload(StudentPayment.payment_option),
            selectinload(StudentPayment.changes).selectinload(StudentPaymentChange.admin_user),
        )
        if student_id is not None:
            statement = statement.where(StudentPayment.student_id == student_id)
        if payment_period_id is not None:
            statement = statement.where(
                StudentPayment.payment_period_id == payment_period_id
            )
        return list(self._session.scalars(statement.order_by(StudentPayment.created_at)))

    def save(self, student_payment: StudentPayment) -> StudentPayment:
        self._session.add(student_payment)
        self._session.flush()
        return student_payment

    def count_by_status(self, payment_period_id: str | None = None) -> dict[str, int]:
        statement = select(StudentPayment.status, func.count()).group_by(
            StudentPayment.status
        )
        if payment_period_id is not None:
            statement = statement.where(
                StudentPayment.payment_period_id == payment_period_id
            )
        return {status: int(count) for status, count in self._session.execute(statement)}
