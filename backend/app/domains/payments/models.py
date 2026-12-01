from datetime import UTC, date, datetime
from decimal import Decimal
from uuid import uuid4

from sqlalchemy import (
    JSON,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.base import Base
from backend.app.domains.auth.models import AdminUser
from backend.app.domains.school_operations.models import Student


def new_uuid() -> str:
    return str(uuid4())


ACTIVE_STATUS = "active"
ARCHIVED_STATUS = "archived"
PAYMENT_STATUSES = {"paid", "pending", "overdue"}
PERIOD_TYPES = {"month", "term", "custom"}
DEFAULT_CURRENCY = "GBP"


class PaymentOption(Base):
    __tablename__ = "payment_options"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    name: Mapped[str] = mapped_column(String(200), index=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String(2000))
    status: Mapped[str] = mapped_column(
        String(32), default=ACTIVE_STATUS, index=True, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    archived_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    student_payments: Mapped[list["StudentPayment"]] = relationship(
        back_populates="payment_option"
    )


class PaymentPeriod(Base):
    __tablename__ = "payment_periods"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    label: Mapped[str] = mapped_column(String(200), nullable=False)
    period_type: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    start_date: Mapped[date | None] = mapped_column(Date, index=True)
    end_date: Mapped[date | None] = mapped_column(Date, index=True)
    status: Mapped[str] = mapped_column(
        String(32), default=ACTIVE_STATUS, index=True, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    archived_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    student_payments: Mapped[list["StudentPayment"]] = relationship(
        back_populates="payment_period"
    )


class StudentPayment(Base):
    __tablename__ = "student_payments"
    __table_args__ = (
        UniqueConstraint(
            "student_id",
            "payment_period_id",
            name="uq_student_payments_student_period",
        ),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    student_id: Mapped[str] = mapped_column(ForeignKey("students.id"), index=True)
    payment_period_id: Mapped[str] = mapped_column(
        ForeignKey("payment_periods.id"), index=True
    )
    payment_option_id: Mapped[str | None] = mapped_column(
        ForeignKey("payment_options.id"), index=True
    )
    amount_due: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    amount_paid: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    currency: Mapped[str] = mapped_column(
        String(3), default=DEFAULT_CURRENCY, nullable=False
    )
    status: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    paid_on: Mapped[date | None] = mapped_column(Date)
    due_date: Mapped[date | None] = mapped_column(Date)
    notes: Mapped[str | None] = mapped_column(String(4000))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    student: Mapped[Student] = relationship()
    payment_period: Mapped[PaymentPeriod] = relationship(
        back_populates="student_payments"
    )
    payment_option: Mapped[PaymentOption | None] = relationship(
        back_populates="student_payments"
    )
    changes: Mapped[list["StudentPaymentChange"]] = relationship(
        cascade="all, delete-orphan",
        order_by="StudentPaymentChange.created_at.desc()",
    )


class StudentPaymentChange(Base):
    """Who changed a payment record, when, and what: {field: [old, new]}."""

    __tablename__ = "student_payment_changes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    student_payment_id: Mapped[str] = mapped_column(
        ForeignKey("student_payments.id", ondelete="CASCADE"), index=True, nullable=False
    )
    admin_user_id: Mapped[str | None] = mapped_column(
        ForeignKey("admin_users.id", ondelete="SET NULL")
    )
    changes: Mapped[dict] = mapped_column(JSON, nullable=False)
    # Set in Python: microsecond timestamps keep the history in order.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )

    admin_user: Mapped[AdminUser | None] = relationship()

    @property
    def changed_by(self) -> str | None:
        return self.admin_user.display_name if self.admin_user else None
