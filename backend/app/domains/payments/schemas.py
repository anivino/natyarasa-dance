from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from backend.app.domains.payments.models import DEFAULT_CURRENCY


class PaymentOptionCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)


class PaymentOptionUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)


class PaymentPeriodBase(BaseModel):
    label: str | None = Field(default=None, max_length=200)
    period_type: str | None = Field(default=None, pattern="^(month|term|custom)$")
    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode="after")
    def validate_date_range(self) -> "PaymentPeriodBase":
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("Period end date cannot be before start date.")
        return self


class PaymentPeriodCreateRequest(PaymentPeriodBase):
    label: str = Field(min_length=1, max_length=200)
    period_type: str = Field(pattern="^(month|term|custom)$")


class PaymentPeriodUpdateRequest(PaymentPeriodBase):
    pass


class StudentPaymentBase(BaseModel):
    payment_option_id: str | None = None
    amount_due: Decimal | None = Field(default=None, ge=0)
    amount_paid: Decimal | None = Field(default=None, ge=0)
    currency: str = Field(default=DEFAULT_CURRENCY, min_length=3, max_length=3)
    status: str | None = Field(default=None, pattern="^(paid|pending|overdue)$")
    paid_on: date | None = None
    due_date: date | None = None
    notes: str | None = Field(default=None, max_length=4000)


class StudentPaymentUpsertRequest(StudentPaymentBase):
    student_id: str
    payment_period_id: str
    status: str = Field(pattern="^(paid|pending|overdue)$")


class StudentPaymentUpdateRequest(StudentPaymentBase):
    pass


class PaymentOptionSummary(BaseModel):
    id: str
    name: str
    status: str

    model_config = ConfigDict(from_attributes=True)


class PaymentPeriodSummary(BaseModel):
    id: str
    label: str
    period_type: str
    status: str

    model_config = ConfigDict(from_attributes=True)


class PaymentOptionResponse(BaseModel):
    id: str
    name: str
    description: str | None
    status: str
    created_at: datetime
    updated_at: datetime
    archived_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class PaymentPeriodResponse(BaseModel):
    id: str
    label: str
    period_type: str
    start_date: date | None
    end_date: date | None
    status: str
    created_at: datetime
    updated_at: datetime
    archived_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class StudentPaymentChangeResponse(BaseModel):
    id: str
    changes: dict[str, list[str | None]]
    changed_by: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class StudentPaymentResponse(BaseModel):
    id: str
    student_id: str
    payment_period_id: str
    payment_option_id: str | None
    amount_due: Decimal | None
    amount_paid: Decimal | None
    currency: str
    status: str
    paid_on: date | None
    due_date: date | None
    notes: str | None
    created_at: datetime
    updated_at: datetime
    payment_period: PaymentPeriodSummary | None = None
    payment_option: PaymentOptionSummary | None = None
    changes: list[StudentPaymentChangeResponse] = []

    model_config = ConfigDict(from_attributes=True)


class PaymentOptionListResponse(BaseModel):
    payment_options: list[PaymentOptionResponse]


class PaymentPeriodListResponse(BaseModel):
    payment_periods: list[PaymentPeriodResponse]


class StudentPaymentListResponse(BaseModel):
    student_payments: list[StudentPaymentResponse]


class PaymentSummaryResponse(BaseModel):
    paid_count: int
    pending_count: int
    overdue_count: int
    total_count: int
